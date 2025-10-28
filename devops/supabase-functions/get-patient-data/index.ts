// Supabase Edge Function: Get Patient Data with RLS
// This demonstrates how Keycloak JWT claims flow through to PostgreSQL RLS
// Deploy: supabase functions deploy get-patient-data

import { serve } from "https://deno.land/std@0.168.0/http/server.ts"
import { createClient } from 'https://esm.sh/@supabase/supabase-js@2'

const SUPABASE_URL = Deno.env.get('SUPABASE_URL') || 'http://kong:8000'
const SUPABASE_ANON_KEY = Deno.env.get('SUPABASE_ANON_KEY')!

serve(async (req) => {
    const corsHeaders = {
        'Access-Control-Allow-Origin': '*',
        'Access-Control-Allow-Headers': 'authorization, x-client-info, apikey, content-type',
    }

    if (req.method === 'OPTIONS') {
        return new Response('ok', { headers: corsHeaders })
    }

    try {
        // Extract Keycloak token from Authorization header
        const authHeader = req.headers.get('Authorization')
        if (!authHeader) {
            throw new Error('Missing Authorization header')
        }

        // Create Supabase client with Keycloak token
        // The token will be forwarded to PostgREST which sets request.jwt.claim.*
        const supabase = createClient(SUPABASE_URL, SUPABASE_ANON_KEY, {
            global: {
                headers: {
                    Authorization: authHeader,
                },
            },
        })

        // Query patients - RLS policies will automatically filter based on JWT claims
        const { data: patients, error: patientsError } = await supabase
            .from('patients')
            .select('*')
            .order('created_at', { ascending: false })

        if (patientsError) throw patientsError

        // Query current user info from auth helper functions
        const { data: userInfo, error: userError } = await supabase
            .rpc('get_current_user_info')

        // Response includes:
        // - Patients filtered by RLS (doctors see all, patients see only their own)
        // - User info extracted from JWT claims
        return new Response(
            JSON.stringify({
                success: true,
                user: userInfo || {
                    note: 'Call auth.user_id(), auth.user_roles() in your queries'
                },
                patients: patients,
                count: patients?.length || 0,
            }),
            {
                headers: { ...corsHeaders, 'Content-Type': 'application/json' },
            }
        )
    } catch (error) {
        console.error('Error:', error)
        return new Response(
            JSON.stringify({ error: error.message }),
            {
                status: 400,
                headers: { ...corsHeaders, 'Content-Type': 'application/json' },
            }
        )
    }
})

/* Example PostgreSQL function to expose user info:

CREATE OR REPLACE FUNCTION public.get_current_user_info()
RETURNS json AS $$
  SELECT json_build_object(
    'user_id', auth.user_id(),
    'email', auth.user_email(),
    'username', auth.username(),
    'roles', auth.user_roles(),
    'fhir_patient_id', auth.fhir_patient_id()
  );
$$ LANGUAGE sql STABLE SECURITY DEFINER;

GRANT EXECUTE ON FUNCTION public.get_current_user_info TO authenticator;

*/