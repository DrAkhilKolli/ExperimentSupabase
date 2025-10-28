# SSL/TLS and HTTPS Configuration

This document provides SSL/TLS configuration for deploying CliniDeskUI with HTTPS and HSTS.

## 🔒 SSL/TLS Requirements

For healthcare applications, SSL/TLS is mandatory to protect PHI (Protected Health Information) in transit. CliniDeskUI enforces HTTPS in production environments.

## 📋 Configuration Options

### 1. Nginx Configuration with SSL/TLS and HSTS

Create `/etc/nginx/sites-available/clinideskui`:

```nginx
# Redirect HTTP to HTTPS
server {
    listen 80;
    listen [::]:80;
    server_name yourdomain.com www.yourdomain.com;
    
    # Force HTTPS redirect
    return 301 https://$server_name$request_uri;
}

# HTTPS Server
server {
    listen 443 ssl http2;
    listen [::]:443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    # SSL Certificate Configuration
    ssl_certificate /etc/ssl/certs/yourdomain.com.crt;
    ssl_certificate_key /etc/ssl/private/yourdomain.com.key;
    
    # SSL Certificate Chain (if applicable)
    ssl_trusted_certificate /etc/ssl/certs/yourdomain.com.chain.crt;

    # SSL Protocols and Ciphers (Strong encryption only)
    ssl_protocols TLSv1.2 TLSv1.3;
    ssl_ciphers 'ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384';
    ssl_prefer_server_ciphers off;

    # SSL Session Configuration
    ssl_session_timeout 1d;
    ssl_session_cache shared:SSL:50m;
    ssl_session_tickets off;

    # OCSP Stapling
    ssl_stapling on;
    ssl_stapling_verify on;
    resolver 8.8.8.8 8.8.4.4 valid=300s;
    resolver_timeout 5s;

    # Security Headers
    add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    add_header X-Frame-Options "DENY" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-XSS-Protection "1; mode=block" always;
    add_header Referrer-Policy "strict-origin-when-cross-origin" always;
    add_header Permissions-Policy "geolocation=(), microphone=(), camera=()" always;
    
    # Content Security Policy
    add_header Content-Security-Policy "default-src 'self'; script-src 'self' 'unsafe-inline' 'unsafe-eval' https://cdn.logrocket.io; style-src 'self' 'unsafe-inline'; img-src 'self' data: https:; font-src 'self' data:; connect-src 'self' https://api.yourdomain.com wss://api.yourdomain.com https://*.logrocket.io https://*.logrocket.com; frame-ancestors 'none'; base-uri 'self'; form-action 'self';" always;

    # Root directory
    root /var/www/clinideskui/build;
    index index.html;

    # Enable gzip compression
    gzip on;
    gzip_vary on;
    gzip_min_length 1024;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript image/svg+xml;
    gzip_disable "msie6";

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg|woff|woff2|ttf|eot)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
        add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    }

    # Handle client-side routing
    location / {
        try_files $uri $uri/ /index.html;
        add_header Strict-Transport-Security "max-age=63072000; includeSubDomains; preload" always;
    }

    # Deny access to sensitive files
    location ~ /\. {
        deny all;
        access_log off;
        log_not_found off;
    }

    # API proxy (if backend is on same server)
    location /api/ {
        proxy_pass http://localhost:8080/;
        proxy_http_version 1.1;
        proxy_set_header Upgrade $http_upgrade;
        proxy_set_header Connection 'upgrade';
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_cache_bypass $http_upgrade;
        
        # Timeouts
        proxy_connect_timeout 60s;
        proxy_send_timeout 60s;
        proxy_read_timeout 60s;
    }

    # Access and error logs
    access_log /var/log/nginx/clinideskui_access.log;
    error_log /var/log/nginx/clinideskui_error.log;
}
```

### 2. Apache Configuration with SSL/TLS

Create `/etc/apache2/sites-available/clinideskui-ssl.conf`:

```apache
<VirtualHost *:80>
    ServerName yourdomain.com
    ServerAlias www.yourdomain.com
    
    # Force HTTPS redirect
    Redirect permanent / https://yourdomain.com/
</VirtualHost>

<VirtualHost *:443>
    ServerName yourdomain.com
    ServerAlias www.yourdomain.com
    DocumentRoot /var/www/clinideskui/build

    # SSL Configuration
    SSLEngine on
    SSLCertificateFile /etc/ssl/certs/yourdomain.com.crt
    SSLCertificateKeyFile /etc/ssl/private/yourdomain.com.key
    SSLCertificateChainFile /etc/ssl/certs/yourdomain.com.chain.crt

    # SSL Protocol Configuration
    SSLProtocol all -SSLv3 -TLSv1 -TLSv1.1
    SSLCipherSuite ECDHE-ECDSA-AES128-GCM-SHA256:ECDHE-RSA-AES128-GCM-SHA256:ECDHE-ECDSA-AES256-GCM-SHA384:ECDHE-RSA-AES256-GCM-SHA384:ECDHE-ECDSA-CHACHA20-POLY1305:ECDHE-RSA-CHACHA20-POLY1305:DHE-RSA-AES128-GCM-SHA256:DHE-RSA-AES256-GCM-SHA384
    SSLHonorCipherOrder off

    # HSTS Header
    Header always set Strict-Transport-Security "max-age=63072000; includeSubDomains; preload"
    
    # Security Headers
    Header always set X-Frame-Options "DENY"
    Header always set X-Content-Type-Options "nosniff"
    Header always set X-XSS-Protection "1; mode=block"
    Header always set Referrer-Policy "strict-origin-when-cross-origin"
    Header always set Permissions-Policy "geolocation=(), microphone=(), camera=()"

    # Handle client-side routing
    <Directory "/var/www/clinideskui/build">
        Options Indexes FollowSymLinks
        AllowOverride All
        Require all granted
        
        RewriteEngine On
        RewriteBase /
        RewriteRule ^index\.html$ - [L]
        RewriteCond %{REQUEST_FILENAME} !-f
        RewriteCond %{REQUEST_FILENAME} !-d
        RewriteRule . /index.html [L]
    </Directory>

    # Logs
    ErrorLog ${APACHE_LOG_DIR}/clinideskui_error.log
    CustomLog ${APACHE_LOG_DIR}/clinideskui_access.log combined
</VirtualHost>
```

## 🔐 Obtaining SSL Certificates

### Option 1: Let's Encrypt (Free, Recommended)

```bash
# Install Certbot
sudo apt-get update
sudo apt-get install certbot python3-certbot-nginx

# For Nginx
sudo certbot --nginx -d yourdomain.com -d www.yourdomain.com

# For Apache
sudo certbot --apache -d yourdomain.com -d www.yourdomain.com

# Auto-renewal (already configured by certbot)
sudo certbot renew --dry-run
```

### Option 2: Commercial SSL Certificate

1. Generate CSR (Certificate Signing Request):
```bash
openssl req -new -newkey rsa:2048 -nodes \
  -keyout yourdomain.com.key \
  -out yourdomain.com.csr
```

2. Submit CSR to Certificate Authority (CA)
3. Download and install certificate files

### Option 3: Self-Signed Certificate (Development Only)

```bash
# Generate self-signed certificate
openssl req -x509 -nodes -days 365 -newkey rsa:2048 \
  -keyout localhost.key \
  -out localhost.crt \
  -subj "/C=US/ST=State/L=City/O=Organization/CN=localhost"

# Use in development only - browsers will show warnings
```

## 📊 Testing SSL Configuration

### 1. SSL Labs Test
Visit: https://www.ssllabs.com/ssltest/

Expected Rating: **A or A+**

### 2. Command Line Testing
```bash
# Test SSL connection
openssl s_client -connect yourdomain.com:443 -tls1_2

# Check certificate
openssl s_client -connect yourdomain.com:443 -showcerts

# Verify HSTS header
curl -I https://yourdomain.com | grep -i strict
```

### 3. Browser Testing
- Check for padlock icon
- Verify certificate details
- Test mixed content warnings

## 🔧 Environment Variables

Update `.env.production`:

```bash
# Force HTTPS in production
VITE_FORCE_HTTPS=true
VITE_HSTS_MAX_AGE=63072000
VITE_API_BASE_URL=https://api.yourdomain.com
VITE_WS_URL=wss://api.yourdomain.com/ws
```

## ⚙️ Application-Level HTTPS Enforcement

The application automatically enforces HTTPS in production. Add this to your code if needed:

```typescript
// Redirect to HTTPS if not already
if (import.meta.env.PROD && window.location.protocol !== 'https:') {
  window.location.href = 'https:' + window.location.href.substring(window.location.protocol.length);
}
```

## 🎯 HSTS Preload

For maximum security, submit your domain to HSTS preload list:

1. Visit: https://hstspreload.org/
2. Enter your domain
3. Verify requirements:
   - Serve valid certificate
   - Redirect from HTTP to HTTPS
   - Serve all subdomains over HTTPS
   - Serve HSTS header with:
     - `max-age` at least 31536000 seconds (1 year)
     - `includeSubDomains` directive
     - `preload` directive

## 📋 Security Checklist

- [ ] SSL certificate installed and valid
- [ ] Certificate auto-renewal configured
- [ ] TLS 1.2 and 1.3 only (no TLS 1.0/1.1)
- [ ] Strong cipher suites configured
- [ ] HSTS header with max-age >= 1 year
- [ ] HSTS preload submitted
- [ ] HTTP to HTTPS redirect working
- [ ] Mixed content warnings resolved
- [ ] All security headers present
- [ ] SSL Labs test score A or A+
- [ ] Certificate expiration monitoring
- [ ] Backup of certificate and key files

## 🚨 Troubleshooting

### Common Issues

1. **Mixed Content Warnings**
   - Check all resources use HTTPS
   - Update API URLs to use HTTPS
   - Review CSP headers

2. **Certificate Not Trusted**
   - Verify certificate chain is complete
   - Check intermediate certificates
   - Test with SSL Labs

3. **HSTS Not Working**
   - Clear browser HSTS cache
   - Verify header syntax
   - Check HTTPS is working first

4. **Performance Issues**
   - Enable HTTP/2
   - Use OCSP stapling
   - Configure SSL session caching

## 📚 Additional Resources

- [Mozilla SSL Configuration Generator](https://ssl-config.mozilla.org/)
- [SSL Labs Testing Tool](https://www.ssllabs.com/ssltest/)
- [Let's Encrypt Documentation](https://letsencrypt.org/docs/)
- [OWASP TLS Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/Transport_Layer_Protection_Cheat_Sheet.html)

---

**IMPORTANT**: Always test SSL configuration in staging before deploying to production!
