-- Create initial admin user for Studio access
-- This script creates a default admin user for local development
-- CHANGE THESE CREDENTIALS BEFORE PRODUCTION USE
-- Password: Admin123!@# (or set via ADMIN_PASSWORD env var)

-- Check if admin user already exists, if not create one
DO $$
DECLARE
    admin_exists boolean;
    admin_user_id uuid;
    admin_email text := COALESCE(current_setting('app.admin_email', true), 'admin@clinivault.local');
    admin_password text := COALESCE(current_setting('app.admin_password', true), 'Admin123!@#');
    admin_name text := COALESCE(current_setting('app.admin_name', true), 'CliniVault Administrator');
BEGIN
    -- Check if user exists
    SELECT EXISTS(
        SELECT 1 FROM auth.users 
        WHERE email = admin_email
    ) INTO admin_exists;
    
    IF NOT admin_exists THEN
        RAISE NOTICE '🔧 Creating admin user...';
        
        -- Insert admin user into auth.users
        INSERT INTO auth.users (
            instance_id,
            id,
            aud,
            role,
            email,
            encrypted_password,
            email_confirmed_at,
            raw_app_meta_data,
            raw_user_meta_data,
            is_super_admin,
            is_sso_user,
            created_at,
            updated_at,
            confirmation_token,
            recovery_token
        ) VALUES (
            '00000000-0000-0000-0000-000000000000',
            gen_random_uuid(),
            'authenticated',
            'authenticated',
            admin_email,
            crypt(admin_password, gen_salt('bf')),
            NOW(),
            jsonb_build_object(
                'provider', 'email',
                'providers', jsonb_build_array('email'),
                'role', 'service_role'
            ),
            jsonb_build_object(
                'name', admin_name,
                'is_admin', true,
                'full_name', admin_name
            ),
            true,
            false,
            NOW(),
            NOW(),
            '',
            ''
        )
        RETURNING id INTO admin_user_id;
        
        RAISE NOTICE '✅ Admin user created successfully!';
        RAISE NOTICE '📧 Email: %', admin_email;
        RAISE NOTICE '🔑 Password: %', admin_password;
        RAISE NOTICE '👤 Name: %', admin_name;
        RAISE NOTICE '⚠️  IMPORTANT: Change these credentials in production!';
        RAISE NOTICE '🌐 Access Studio at: http://localhost:54323';
        
        -- Create identity for the admin user
        INSERT INTO auth.identities (
            id,
            user_id,
            identity_data,
            provider,
            last_sign_in_at,
            created_at,
            updated_at
        ) VALUES (
            gen_random_uuid(),
            admin_user_id,
            jsonb_build_object(
                'sub', admin_user_id::text,
                'email', admin_email,
                'email_verified', true
            ),
            'email',
            NOW(),
            NOW(),
            NOW()
        );
        
        RAISE NOTICE '✅ Admin identity created';
        
    ELSE
        RAISE NOTICE 'ℹ️  Admin user already exists: %', admin_email;
    END IF;
    
EXCEPTION
    WHEN OTHERS THEN
        RAISE WARNING '❌ Error creating admin user: %', SQLERRM;
        RAISE WARNING '📝 This is not critical - you can create users manually via Studio';
END $$;
