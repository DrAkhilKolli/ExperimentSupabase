// Supabase Edge Function: File Proxy
// Manages file access to S3 with authentication and authorization

import { serve } from "https://deno.land/std@0.168.0/http/server.ts"
import { createClient } from "https://esm.sh/@supabase/supabase-js@2"
import { S3Client, GetObjectCommand, PutObjectCommand } from "https://esm.sh/@aws-sdk/client-s3@3"
import { getSignedUrl } from "https://esm.sh/@aws-sdk/s3-request-presigner@3"

const corsHeaders = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type, x-tenant',
}

serve(async (req) => {
    if (req.method === 'OPTIONS') {
        return new Response('ok', { headers: corsHeaders })
    }

    try {
        const supabaseUrl = Deno.env.get('SUPABASE_URL')!
        const supabaseKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!
        const supabase = createClient(supabaseUrl, supabaseKey)

        // Verify auth
        const authHeader = req.headers.get('Authorization')
        if (!authHeader) {
            throw new Error('Missing authorization header')
        }

        const token = authHeader.replace('Bearer ', '')
        const { data: { user }, error: authError } = await supabase.auth.getUser(token)

        if (authError || !user) {
            throw new Error('Unauthorized')
        }

        const tenantId = req.headers.get('X-TENANT') || user.user_metadata?.tenant_id
        if (!tenantId) {
            throw new Error('Missing tenant identifier')
        }

        // Initialize S3 client
        const s3Client = new S3Client({
            region: Deno.env.get('AWS_REGION') || 'us-east-1',
            endpoint: Deno.env.get('AWS_S3_ENDPOINT') || undefined,
            credentials: {
                accessKeyId: Deno.env.get('AWS_ACCESS_KEY_ID')!,
                secretAccessKey: Deno.env.get('AWS_SECRET_ACCESS_KEY')!,
            },
            forcePathStyle: Deno.env.get('USE_LOCALSTACK') === 'true',
        })

        const url = new URL(req.url)
        const pathParts = url.pathname.split('/').filter(p => p)
        const fileId = pathParts[pathParts.length - 1]

        switch (req.method) {
            case 'GET':
                return await getFile(supabase, s3Client, user.id, tenantId, fileId)

            case 'POST':
                const formData = await req.formData()
                return await uploadFile(supabase, s3Client, user.id, tenantId, formData)

            case 'DELETE':
                return await deleteFile(supabase, s3Client, user.id, tenantId, fileId)

            default:
                return new Response('Method not allowed', { status: 405, headers: corsHeaders })
        }
    } catch (error) {
        return new Response(
            JSON.stringify({ error: error.message }),
            { status: 400, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
        )
    }
})

async function getFile(
    supabase: any,
    s3Client: S3Client,
    userId: string,
    tenantId: string,
    fileId: string
) {
    // Check file metadata and permissions
    const { data: fileMetadata, error } = await supabase
        .from('files')
        .select('*')
        .eq('id', fileId)
        .eq('tenant_id', tenantId)
        .single()

    if (error || !fileMetadata) {
        throw new Error('File not found')
    }

    // Check access: owner, shared with user, or public
    const hasAccess =
        fileMetadata.owner_id === userId ||
        fileMetadata.access_policy === 'public' ||
        fileMetadata.shared_with?.includes(userId)

    if (!hasAccess) {
        throw new Error('Access denied')
    }

    // Generate presigned URL
    const bucket = Deno.env.get('AWS_S3_BUCKET')!
    const key = `${tenantId}/${fileMetadata.owner_id}/${fileId}`

    const command = new GetObjectCommand({ Bucket: bucket, Key: key })
    const presignedUrl = await getSignedUrl(s3Client, command, { expiresIn: 3600 }) // 1 hour

    return new Response(
        JSON.stringify({
            data: {
                file: fileMetadata,
                url: presignedUrl,
                expiresIn: 3600,
            }
        }),
        { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    )
}

async function uploadFile(
    supabase: any,
    s3Client: S3Client,
    userId: string,
    tenantId: string,
    formData: FormData
) {
    const file = formData.get('file') as File
    if (!file) {
        throw new Error('No file provided')
    }

    const metadata = JSON.parse(formData.get('metadata') as string || '{}')
    const fileId = crypto.randomUUID()
    const bucket = Deno.env.get('AWS_S3_BUCKET')!
    const key = `${tenantId}/${userId}/${fileId}`

    // Upload to S3
    const buffer = await file.arrayBuffer()
    const uploadCommand = new PutObjectCommand({
        Bucket: bucket,
        Key: key,
        Body: new Uint8Array(buffer),
        ContentType: file.type,
        Metadata: {
            'user-id': userId,
            'tenant-id': tenantId,
            'original-name': file.name,
        }
    })

    await s3Client.send(uploadCommand)

    // Save metadata to Supabase
    const { data, error } = await supabase
        .from('files')
        .insert({
            id: fileId,
            tenant_id: tenantId,
            owner_id: userId,
            filename: file.name,
            content_type: file.type,
            size: file.size,
            s3_key: key,
            access_policy: metadata.access_policy || 'private',
            shared_with: metadata.shared_with || [],
            tags: metadata.tags || [],
        })
        .select()
        .single()

    if (error) {
        throw error
    }

    return new Response(
        JSON.stringify({ data }),
        { status: 201, headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    )
}

async function deleteFile(
    supabase: any,
    s3Client: S3Client,
    userId: string,
    tenantId: string,
    fileId: string
) {
    // Verify ownership
    const { data: fileMetadata, error } = await supabase
        .from('files')
        .select('*')
        .eq('id', fileId)
        .eq('tenant_id', tenantId)
        .eq('owner_id', userId)
        .single()

    if (error || !fileMetadata) {
        throw new Error('File not found or access denied')
    }

    // Delete from S3 (implement if needed)
    // await s3Client.send(new DeleteObjectCommand({...}))

    // Delete metadata
    const { error: deleteError } = await supabase
        .from('files')
        .delete()
        .eq('id', fileId)

    if (deleteError) {
        throw deleteError
    }

    return new Response(
        JSON.stringify({ message: 'File deleted successfully' }),
        { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    )
}
