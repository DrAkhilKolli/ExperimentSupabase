# Deployment Guide

This guide covers various deployment options for CliniDeskUI, from development to production environments.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Environment Configuration](#environment-configuration)
- [Local Development](#local-development)
- [Production Build](#production-build)
- [Deployment Options](#deployment-options)
- [Docker Deployment](#docker-deployment)
- [Cloud Deployment](#cloud-deployment)
- [Security Considerations](#security-considerations)
- [Monitoring](#monitoring)
- [Troubleshooting](#troubleshooting)

## Prerequisites

### System Requirements
- Node.js 16.x or higher
- npm 8.x or higher (or yarn 1.22.x+)
- Git
- Modern web browser (Chrome 90+, Firefox 88+, Safari 14+, Edge 90+)

### For Production
- SSL certificate for HTTPS
- Domain name (recommended)
- Cloud provider account (if using cloud deployment)
- CDN (recommended for better performance)

## Environment Configuration

### Environment Variables

Create environment files for different stages:

#### `.env.local` (Development)
```bash
# Application
VITE_APP_NAME=CliniDeskUI
VITE_APP_VERSION=1.0.0
VITE_NODE_ENV=development

# API Configuration (when backend is ready)
VITE_API_BASE_URL=http://localhost:8080/api
VITE_WS_URL=ws://localhost:8080/ws

# Features
VITE_ENABLE_AI_FEATURES=true
VITE_ENABLE_MOCK_DATA=true
VITE_DEBUG_MODE=true

# Analytics (optional)
VITE_ANALYTICS_ID=your_analytics_id
```

#### `.env.production`
```bash
# Application
VITE_APP_NAME=CliniDeskUI
VITE_APP_VERSION=1.0.0
VITE_NODE_ENV=production

# API Configuration
VITE_API_BASE_URL=https://api.yourdomain.com/api
VITE_WS_URL=wss://api.yourdomain.com/ws

# Features
VITE_ENABLE_AI_FEATURES=true
VITE_ENABLE_MOCK_DATA=false
VITE_DEBUG_MODE=false

# CDN
VITE_CDN_URL=https://cdn.yourdomain.com
VITE_ASSETS_URL=https://assets.yourdomain.com

# Analytics
VITE_ANALYTICS_ID=your_production_analytics_id

# Security
VITE_CSP_NONCE=your_csp_nonce
```

## Local Development

### Quick Start
```bash
# Clone repository
git clone https://github.com/DrAkhilKolli/CliniDeskUI.git
cd CliniDeskUI

# Install dependencies
npm install

# Start development server
npm run dev
```

### Development Server Configuration
The development server runs on `http://localhost:3000` by default. You can customize this in `vite.config.ts`:

```typescript
export default defineConfig({
  server: {
    port: 3000,
    host: true, // Allow external connections
    open: true, // Open browser automatically
    cors: true,
    proxy: {
      '/api': {
        target: 'http://localhost:8080',
        changeOrigin: true,
        secure: false
      }
    }
  }
});
```

## Production Build

### Build Process
```bash
# Install dependencies
npm ci --only=production

# Build for production
npm run build

# Preview production build locally
npm run preview
```

### Build Optimization
The production build includes:
- TypeScript compilation
- Code minification and tree shaking
- Asset optimization
- CSS purging (unused Tailwind classes removed)
- Bundle splitting for optimal loading

### Build Output
```
build/
├── assets/
│   ├── index-[hash].js
│   ├── index-[hash].css
│   └── [other-assets]
├── index.html
└── favicon.ico
```

## Deployment Options

### 1. Static Hosting (Recommended for Frontend)

#### Vercel
```bash
# Install Vercel CLI
npm i -g vercel

# Deploy
vercel

# For production
vercel --prod
```

Create `vercel.json`:
```json
{
  "version": 2,
  "builds": [
    {
      "src": "package.json",
      "use": "@vercel/static-build",
      "config": {
        "distDir": "build"
      }
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "/index.html"
    }
  ],
  "headers": [
    {
      "source": "/(.*)",
      "headers": [
        {
          "key": "X-Content-Type-Options",
          "value": "nosniff"
        },
        {
          "key": "X-Frame-Options",
          "value": "DENY"
        },
        {
          "key": "X-XSS-Protection",
          "value": "1; mode=block"
        }
      ]
    }
  ]
}
```

#### Netlify
```bash
# Install Netlify CLI
npm install -g netlify-cli

# Build and deploy
npm run build
netlify deploy --prod --dir=build
```

Create `netlify.toml`:
```toml
[build]
  command = "npm run build"
  publish = "build"

[[redirects]]
  from = "/*"
  to = "/index.html"
  status = 200

[build.environment]
  NODE_VERSION = "18"

[[headers]]
  for = "/*"
  [headers.values]
    X-Frame-Options = "DENY"
    X-XSS-Protection = "1; mode=block"
    X-Content-Type-Options = "nosniff"
    Referrer-Policy = "strict-origin-when-cross-origin"
```

### 2. Traditional Web Server

#### Nginx Configuration
```nginx
server {
    listen 80;
    server_name yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com;

    ssl_certificate /path/to/your/certificate.crt;
    ssl_certificate_key /path/to/your/private.key;

    root /var/www/clinideskui/build;
    index index.html;

    # Enable gzip compression
    gzip on;
    gzip_types text/plain text/css application/json application/javascript text/xml application/xml application/xml+rss text/javascript;

    # Cache static assets
    location ~* \.(js|css|png|jpg|jpeg|gif|ico|svg)$ {
        expires 1y;
        add_header Cache-Control "public, immutable";
    }

    # Handle client-side routing
    location / {
        try_files $uri $uri/ /index.html;
    }

    # Security headers
    add_header X-Frame-Options DENY;
    add_header X-Content-Type-Options nosniff;
    add_header X-XSS-Protection "1; mode=block";
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
}
```

#### Apache Configuration
```apache
<VirtualHost *:80>
    ServerName yourdomain.com
    Redirect permanent / https://yourdomain.com/
</VirtualHost>

<VirtualHost *:443>
    ServerName yourdomain.com
    DocumentRoot /var/www/clinideskui/build

    SSLEngine on
    SSLCertificateFile /path/to/your/certificate.crt
    SSLCertificateKeyFile /path/to/your/private.key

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

    # Security headers
    Header always set X-Frame-Options DENY
    Header always set X-Content-Type-Options nosniff
    Header always set X-XSS-Protection "1; mode=block"
    Header always set Strict-Transport-Security "max-age=31536000; includeSubDomains"
</VirtualHost>
```

## Docker Deployment

### Multi-stage Dockerfile
```dockerfile
# Build stage
FROM node:18-alpine AS builder

WORKDIR /app
COPY package*.json ./
RUN npm ci --only=production

COPY . .
RUN npm run build

# Production stage
FROM nginx:alpine AS production

# Copy custom nginx config
COPY nginx.conf /etc/nginx/conf.d/default.conf

# Copy built app
COPY --from=builder /app/build /usr/share/nginx/html

# Add security headers
RUN echo 'add_header X-Frame-Options DENY;' >> /etc/nginx/conf.d/security.conf && \
    echo 'add_header X-Content-Type-Options nosniff;' >> /etc/nginx/conf.d/security.conf && \
    echo 'add_header X-XSS-Protection "1; mode=block";' >> /etc/nginx/conf.d/security.conf

EXPOSE 80
CMD ["nginx", "-g", "daemon off;"]
```

### docker-compose.yml
```yaml
version: '3.8'

services:
  clinideskui:
    build: .
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./ssl:/etc/nginx/ssl:ro
    environment:
      - NODE_ENV=production
    restart: unless-stopped
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost/"]
      interval: 30s
      timeout: 10s
      retries: 3

  # If you have a backend service
  # api:
  #   image: your-backend-image
  #   ports:
  #     - "8080:8080"
  #   environment:
  #     - DATABASE_URL=your_database_url
  #   restart: unless-stopped
```

### Deploy with Docker
```bash
# Build and run
docker-compose up -d

# View logs
docker-compose logs -f

# Update deployment
docker-compose pull
docker-compose up -d --force-recreate
```

## Cloud Deployment

### AWS S3 + CloudFront
```bash
# Build the app
npm run build

# Sync to S3
aws s3 sync build/ s3://your-bucket-name --delete

# Invalidate CloudFront cache
aws cloudfront create-invalidation --distribution-id YOUR_DISTRIBUTION_ID --paths "/*"
```

### Google Cloud Platform
```bash
# Build the app
npm run build

# Deploy to Cloud Storage
gsutil -m rsync -r -d build/ gs://your-bucket-name

# Set up load balancer and CDN as needed
```

### Azure Static Web Apps
```bash
# Install Azure CLI
npm install -g @azure/static-web-apps-cli

# Deploy
swa deploy build/
```

## Security Considerations

### Content Security Policy (CSP)
Add to your HTML head or server headers:
```html
<meta http-equiv="Content-Security-Policy" content="
  default-src 'self';
  script-src 'self' 'unsafe-inline' 'unsafe-eval';
  style-src 'self' 'unsafe-inline';
  img-src 'self' data: https:;
  font-src 'self' data:;
  connect-src 'self' https://api.yourdomain.com wss://api.yourdomain.com;
  frame-ancestors 'none';
">
```

### HTTPS Configuration
- Always use HTTPS in production
- Implement HSTS (HTTP Strict Transport Security)
- Use strong SSL/TLS configuration

### Environment Security
```bash
# Never commit .env files with sensitive data
echo ".env*" >> .gitignore

# Use secret management services for production
# AWS Secrets Manager, Azure Key Vault, etc.
```

## Monitoring

### Health Checks
Create a health check endpoint that monitors:
- Application availability
- API connectivity (when backend is integrated)
- Critical functionality

### Performance Monitoring
```javascript
// Add to your main.tsx or index.html
if ('serviceWorker' in navigator) {
  navigator.serviceWorker.register('/sw.js');
}

// Web Vitals
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

getCLS(console.log);
getFID(console.log);
getFCP(console.log);
getLCP(console.log);
getTTFB(console.log);
```

### Error Tracking
Consider integrating error tracking services:
- Sentry
- LogRocket
- Bugsnag

## Troubleshooting

### Common Issues

#### Build Failures
```bash
# Clear cache and reinstall
rm -rf node_modules package-lock.json
npm install

# Check Node.js version
node --version  # Should be 16+

# Check for TypeScript errors
npm run type-check
```

#### Routing Issues in Production
Ensure your server is configured for client-side routing:
- All routes should serve `index.html`
- Check nginx/apache configuration
- Verify build output includes proper routing setup

#### Performance Issues
```bash
# Analyze bundle size
npm install -g webpack-bundle-analyzer
npx webpack-bundle-analyzer build/static/js/*.js

# Lighthouse audit
npm install -g lighthouse
lighthouse https://yourdomain.com --output=html
```

#### SSL/HTTPS Issues
- Verify certificate installation
- Check certificate chain
- Use SSL testing tools (SSL Labs)

### Debug Mode
Enable debug mode in development:
```bash
VITE_DEBUG_MODE=true npm run dev
```

### Logs
Check application logs:
```bash
# Docker logs
docker-compose logs -f clinideskui

# Server logs (nginx)
tail -f /var/log/nginx/error.log

# Application logs (in browser console)
# Enable verbose logging in development
```

## Backup and Recovery

### Database Backup (Future Backend)
```bash
# PostgreSQL example
pg_dump -h hostname -U username dbname > backup.sql

# MongoDB example
mongodump --host hostname --db dbname --out backup/
```

### Application Backup
```bash
# Backup static files
tar -czf clinideskui-backup-$(date +%Y%m%d).tar.gz build/

# Backup configuration
cp -r nginx.conf docker-compose.yml .env* backup/
```

This deployment guide will be updated as the application evolves and new deployment scenarios are encountered.