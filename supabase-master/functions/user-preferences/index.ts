// Supabase Edge Function: User Preferences
// Manages user-specific settings, themes, and configurations

import { serve } from "https://deno.land/std@0.168.0/http/server.ts"
import { createClient } from "https://esm.sh/@supabase/supabase-js@2"

const corsHeaders = {
    'Access-Control-Allow-Origin': '*',
    'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type, x-tenant',
}

interface UserPreferences {
    user_id: string
    tenant_id: string
    theme: string
    language: string
    timezone: string
    dashboard_layout: object
    notification_settings: object
    accessibility_settings: object
    created_at?: string
    updated_at?: string
}

serve(async (req) => {
    // Handle CORS preflight
    if (req.method === 'OPTIONS') {
        return new Response('ok', { headers: corsHeaders })
    }

    try {
        // Initialize Supabase client
        const supabaseUrl = Deno.env.get('SUPABASE_URL')!
        const supabaseKey = Deno.env.get('SUPABASE_SERVICE_ROLE_KEY')!
        const supabase = createClient(supabaseUrl, supabaseKey)

        // Verify JWT token
        const authHeader = req.headers.get('Authorization')
        if (!authHeader) {
            throw new Error('Missing authorization header')
        }

        const token = authHeader.replace('Bearer ', '')
        const { data: { user }, error: authError } = await supabase.auth.getUser(token)

        if (authError || !user) {
            throw new Error('Unauthorized')
        }

        // Extract tenant from header or token
        const tenantId = req.headers.get('X-TENANT') || user.user_metadata?.tenant_id

        if (!tenantId) {
            throw new Error('Missing tenant identifier')
        }

        // Route based on method
        switch (req.method) {
            case 'GET':
                return await getPreferences(supabase, user.id, tenantId)

            case 'PUT':
            case 'POST':
                const body = await req.json()
                return await savePreferences(supabase, user.id, tenantId, body)

            case 'DELETE':
                return await deletePreferences(supabase, user.id, tenantId)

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

async function getPreferences(supabase: any, userId: string, tenantId: string) {
    const { data, error } = await supabase
        .from('user_preferences')
        .select('*')
        .eq('user_id', userId)
        .eq('tenant_id', tenantId)
        .single()

    if (error && error.code !== 'PGRST116') { // Not found is OK
        throw error
    }

    return new Response(
        JSON.stringify({ data: data || getDefaultPreferences(userId, tenantId) }),
        { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    )
}

async function savePreferences(
    supabase: any,
    userId: string,
    tenantId: string,
    preferences: Partial<UserPreferences>
) {
    const { data, error } = await supabase
        .from('user_preferences')
        .upsert({
            user_id: userId,
            tenant_id: tenantId,
            ...preferences,
            updated_at: new Date().toISOString(),
        })
        .select()
        .single()

    if (error) {
        throw error
    }

    return new Response(
        JSON.stringify({ data }),
        { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    )
}

async function deletePreferences(supabase: any, userId: string, tenantId: string) {
    const { error } = await supabase
        .from('user_preferences')
        .delete()
        .eq('user_id', userId)
        .eq('tenant_id', tenantId)

    if (error) {
        throw error
    }

    return new Response(
        JSON.stringify({ message: 'Preferences deleted successfully' }),
        { headers: { ...corsHeaders, 'Content-Type': 'application/json' } }
    )
}

function getDefaultPreferences(userId: string, tenantId: string): UserPreferences {
    return {
        user_id: userId,
        tenant_id: tenantId,
        theme: 'light',
        language: 'en',
        timezone: 'America/New_York',
        dashboard_layout: { columns: 3, widgets: [] },
        notification_settings: { email: true, push: false, sms: false },
        accessibility_settings: { fontSize: 'medium', contrast: 'normal' },
    }
}
