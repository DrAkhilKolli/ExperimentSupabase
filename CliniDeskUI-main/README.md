
# 🏥 CliniDeskUI - Healthcare Management Dashboard

A modern, AI-powered healthcare management dashboard built with React and TypeScript. This application provides a comprehensive interface for healthcare practitioners to manage patients, appointments, workflows, and billing with an integrated AI assistant.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![React](https://img.shields.io/badge/React-18.3.1-blue.svg)
![TypeScript](https://img.shields.io/badge/TypeScript-Latest-blue.svg)
![Vite](https://img.shields.io/badge/Vite-6.3.5-646CFF.svg)

## 🌟 Features

### 🤖 AI-Powered Dashboard
- **Dynamic Widget Creation**: AI assistant can generate custom charts, tables, and statistics in real-time
- **Intelligent Insights**: ChatGPT-like interface for healthcare data analysis
- **Customizable Layout**: Drag-and-drop dashboard with persistent user preferences

### 👥 Patient Management
- **Comprehensive Patient Profiles**: Detailed patient information management
- **Session Tracking**: AI-assisted patient consultation sessions
- **Custom Page Creation**: Dynamic page generation for specific patient workflows

### 📊 Advanced Analytics
- **Real-time Data Visualization**: Interactive charts and graphs using Recharts
- **Performance Metrics**: Key healthcare indicators and statistics
- **Responsive Design**: Optimized for desktop, tablet, and mobile devices

### 🏥 Healthcare Workflows
- **Appointment Scheduling**: Integrated calendar system
- **Automated Workflows**: Streamlined healthcare processes
- **Billing Management**: Financial tracking and reporting
- **Multi-tab Interface**: Organized workspace for different healthcare functions

## 🛠️ Technology Stack

### Frontend Framework
- **React 18.3.1** - Modern React with concurrent features
- **TypeScript** - Type-safe development
- **Vite 6.3.5** - Lightning-fast build tool and development server

### UI & Styling
- **Radix UI** - Comprehensive headless UI component library (20+ components)
- **Tailwind CSS v4.1.3** - Utility-first CSS framework
- **Lucide React** - Beautiful icon library (487+ icons)
- **Next Themes** - Dark/light mode support

### Specialized Libraries
- **React Grid Layout** - Draggable and resizable dashboard widgets
- **Recharts 2.15.2** - Professional data visualization
- **React Hook Form 7.55.0** - Performant form handling
- **Sonner** - Toast notification system
- **CMDK** - Command palette functionality

### Security & Monitoring
- **Crypto-JS** - AES encryption for sensitive data
- **LogRocket** - Session replay and error tracking
- **SSL/TLS** - HTTPS enforcement with HSTS
- **HIPAA Compliance** - PHI protection and audit logging

### State Management
- **React Context API** - Multiple specialized contexts:
  - Authentication management
  - Patient data handling
  - AI assistant sessions
  - Custom page creation

## 🔒 Security Features

### Data Encryption
- **AES Encryption**: Sensitive data encrypted in localStorage
- **Secure Storage**: Encrypted PHI data handling
- **Key Management**: Environment-based encryption keys

### Monitoring & Error Tracking
- **LogRocket Integration**: Session replay for debugging
- **Automatic PHI Sanitization**: Sensitive data redacted from logs
- **Error Tracking**: Global error handling and reporting
- **Performance Monitoring**: Real-time application metrics

### SSL/TLS Configuration
- **HTTPS Enforcement**: Automatic redirect in production
- **HSTS Support**: HTTP Strict Transport Security
- **Strong Ciphers**: TLS 1.2+ with secure cipher suites
- **Security Headers**: CSP, X-Frame-Options, and more

See [Security Documentation](docs/SECURITY_PRACTICES.md) and [SSL/TLS Configuration](docs/SSL_TLS_CONFIG.md) for details.

## 🚀 Quick Start

### Prerequisites
- Node.js (v16 or higher)
- npm or yarn package manager
- Keycloak server access (for authentication)
- Backend API endpoints configured

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/DrAkhilKolli/CliniDeskUI.git
   cd CliniDeskUI
   ```

2. **Install dependencies**
   ```bash
   npm install
   ```

3. **Configure environment variables**
   ```bash
   cp .env.example .env.local
   # Edit .env.local with your Keycloak and API settings
   ```

4. **Start the development server**
   ```bash
   npm run dev
   ```

5. **Open your browser**
   Navigate to `http://localhost:3000`

### 🎭 Demo Mode (Development)

For UI development and testing **without backend authentication**:

```bash
# Enable demo mode
cp .env.local.demo .env.local

# Start development
npm run dev
```

**Demo Mode Features:**
- ✅ No Keycloak authentication required
- ✅ All features and pages accessible
- ✅ Mock user with all permissions
- ✅ Perfect for UI development and testing

See [Demo Mode Documentation](docs/DEMO_MODE.md) for details.

### Build for Production
```bash
npm run build
```

## 🔌 Backend Integration

CliniDeskUI integrates with multiple backend services secured by Keycloak OIDC:

### 🔐 Keycloak Authentication
- **Realm**: DocSteth
- **Server**: https://devsecure.docsteth.com/
- **Client**: CD (public client)
- **Features**: JWT authentication, role-based access control, automatic token refresh

### 🏥 IBM FHIR Server
- **Endpoint**: `https://api.docsteth.com/fhir`
- **Standard**: FHIR R4
- **Resources**: Patient, Observation, Condition, Appointment, and more
- **Operations**: Search, Create, Update, Delete, $everything

### 🤖 Model Context Protocol (MCP)
- **Endpoint**: `https://api.docsteth.com/mcp`
- **Features**: Session management, context handling, message streaming
- **Tools**: Custom tool registration and execution

### 🧠 LangChain AI Agents
- **Endpoint**: `https://api.docsteth.com/ai`
- **Agents**: Diagnostic assistant, clinical documentation, medical coding, drug interaction, treatment planning
- **Features**: Differential diagnosis, risk prediction, patient education

See [Backend Integration Guide](docs/BACKEND_INTEGRATION.md) for complete documentation.

## 📁 Project Structure

```
src/
├── components/          # Reusable UI components
│   ├── ui/             # Base UI components (Radix + Tailwind)
│   ├── tabs/           # Tab-specific components
│   └── ...             # Feature components
├── contexts/           # React Context providers
│   ├── AuthContext.tsx
│   ├── PatientContext.tsx
│   ├── PatientAssistantContext.tsx
│   └── CustomPagesContext.tsx
├── utils/              # Utility functions
├── styles/             # Global styles and CSS
└── main.tsx           # Application entry point
```

## 🎯 Key Components

### Dashboard Features
- **Dynamic Widget System**: AI-generated dashboard components
- **Responsive Grid Layout**: Fully customizable dashboard
- **Real-time Analytics**: Live healthcare metrics and insights
- **Interactive Charts**: Professional data visualization

### AI Assistant
- **Natural Language Interface**: ChatGPT-like conversation system
- **Context-Aware Responses**: Healthcare-specific AI interactions via LangChain
- **Widget Generation**: Creates charts, tables, and statistics on command
- **Session Management**: Persistent conversation history with MCP
- **6 Specialized Agents**: Diagnostic, documentation, coding, drug interaction, treatment planning, patient education

### Patient Management
- **Patient Profiles**: Comprehensive patient information from FHIR server
- **Session Tracking**: Consultation history and notes
- **Custom Workflows**: Tailored patient care processes
- **FHIR Integration**: Full IBM FHIR R4 support for interoperability
- **Real-time Sync**: Bi-directional data sync with FHIR server

### Authentication & Security
- **Keycloak OIDC**: Enterprise-grade authentication
- **JWT Tokens**: Secure API communication with automatic refresh
- **Role-Based Access**: Granular permissions (admin, doctor, nurse, receptionist)
- **Protected Routes**: Component-level access control
- **PHI Protection**: HIPAA-compliant data handling

## 🔧 Configuration
### Environment Setup
The application uses Vite for development and building. Configuration can be found in:
- `vite.config.ts` - Build and development server settings
- `package.json` - Dependencies and scripts

### Customization
- **Themes**: Modify theme configuration in the components
- **Layout**: Adjust grid layout settings in dashboard components
- **Styling**: Customize Tailwind classes in component files

## 🏥 Healthcare Compliance

### Data Security
- Mock data implementation for demonstration
- Ready for HIPAA-compliant backend integration
- Secure session management architecture

### Accessibility
- WCAG 2.1 AA compliant (via Radix UI)
- Screen reader support
- Keyboard navigation
- High contrast mode support

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 Development Guidelines

### Code Style
- Use TypeScript for all new components
- Follow React functional component patterns
- Implement proper error boundaries
- Write accessible component code

### Testing
- Unit tests for utility functions
- Component testing with React Testing Library
- Integration tests for key workflows

## 🐛 Known Issues

- Mock data implementation (requires backend integration)
- Limited offline functionality
- Performance optimization needed for large datasets

## 🔮 Future Roadmap

- [ ] Real-time collaboration features
- [ ] Advanced AI model integration
- [ ] Mobile app development
- [ ] EHR system integration
- [ ] Telemedicine capabilities
- [ ] Advanced analytics and reporting

## � Documentation

### Core Documentation
- **[README.md](README.md)** - This file, project overview and quick start
- **[Backend Integration Guide](docs/BACKEND_INTEGRATION.md)** - Complete backend API integration documentation
- **[API Documentation](docs/API.md)** - Complete API reference for backend integration
- **[Deployment Guide](docs/DEPLOYMENT.md)** - Multi-platform deployment instructions

### Security Documentation
- **[Security Implementation Summary](docs/SECURITY_IMPLEMENTATION_SUMMARY.md)** - Complete security infrastructure overview
- **[Security Best Practices](docs/SECURITY_PRACTICES.md)** - Comprehensive security guide for developers
- **[Security Training Materials](docs/SECURITY_TRAINING.md)** - 8-hour security training program with hands-on labs
- **[Security Audit Schedule](docs/SECURITY_AUDIT_SCHEDULE.md)** - Automated and manual audit procedures
- **[SSL/TLS Configuration](docs/SSL_TLS_CONFIG.md)** - HTTPS deployment and certificate management
- **[Security Policy](SECURITY.md)** - Vulnerability reporting and disclosure policy

### Development Documentation
- **[Contributing Guidelines](CONTRIBUTING.md)** - How to contribute to the project
- **[Changelog](CHANGELOG.md)** - Version history and release notes
- **[License](LICENSE)** - MIT License terms

### Quick Links
- 🎭 **Demo Mode**: [DEMO_MODE.md](docs/DEMO_MODE.md)
- 🔌 **Backend Integration Guide**: [BACKEND_INTEGRATION.md](docs/BACKEND_INTEGRATION.md)
- 📋 **Backend Integration Summary**: [BACKEND_INTEGRATION_SUMMARY.md](docs/BACKEND_INTEGRATION_SUMMARY.md)
- 🔒 **Security Features**: [SECURITY_PRACTICES.md](docs/SECURITY_PRACTICES.md)
- 🎓 **Security Training**: [SECURITY_TRAINING.md](docs/SECURITY_TRAINING.md)
- 📅 **Audit Schedule**: [SECURITY_AUDIT_SCHEDULE.md](docs/SECURITY_AUDIT_SCHEDULE.md)
- 🔐 **SSL/TLS Setup**: [SSL_TLS_CONFIG.md](docs/SSL_TLS_CONFIG.md)
- 🚀 **Deployment**: [DEPLOYMENT.md](docs/DEPLOYMENT.md)
- 📡 **API Reference**: [API.md](docs/API.md)

## 🔐 Security & Compliance

### CI/CD Security Pipeline
CliniDeskUI includes a comprehensive automated security testing pipeline:
- ✅ **npm audit** - Dependency vulnerability scanning
- ✅ **Snyk** - Continuous security monitoring
- ✅ **TruffleHog** - Secret detection in git history
- ✅ **HIPAA Compliance Checks** - Automated PHI protection validation
- ✅ **Weekly Security Audits** - Scheduled automated security scans

### Security Features
- **AES-256 Encryption** - All PHI data encrypted at rest
- **Rate Limiting** - Brute force attack protection
- **Input Sanitization** - XSS and injection prevention
- **Secure Storage** - Encrypted localStorage for sensitive data
- **Audit Logging** - HIPAA-compliant access logging
- **PHI Masking** - Automatic PHI redaction in logs and errors
- **LogRocket Integration** - Error tracking with PHI sanitization

### Regular Audits
- **Weekly**: Automated security scans, dependency updates
- **Quarterly**: Penetration testing, HIPAA compliance audits, security training
- **Annually**: Third-party security assessment

### Team Training
Complete 8-hour security training program covering:
- Healthcare security fundamentals and HIPAA compliance
- Secure coding practices for healthcare applications
- CliniDeskUI security utilities and features
- Incident response procedures
- Security testing and QA practices

See [Security Implementation Summary](docs/SECURITY_IMPLEMENTATION_SUMMARY.md) for complete details.

## �📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 👨‍⚕️ Author

**Dr. Akhil Kolli**
- GitHub: [@DrAkhilKolli](https://github.com/DrAkhilKolli)
- Project Link: [https://github.com/DrAkhilKolli/CliniDeskUI](https://github.com/DrAkhilKolli/CliniDeskUI)

## 🙏 Acknowledgments

- React and TypeScript communities
- Radix UI for accessible components
- Shadcn/ui for component inspiration
- Tailwind CSS for utility-first styling
- Healthcare professionals for feature insights
- Open-source contributors

---

⭐ **Star this repository if you find it helpful!**  