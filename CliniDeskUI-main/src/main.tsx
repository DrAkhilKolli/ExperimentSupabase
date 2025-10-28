
  import { createRoot } from "react-dom/client";
import App from "./App.tsx";
import "./index.css";
import "./styles/responsive.css";
import { initializeMonitoring, setupGlobalErrorHandling } from "./utils/monitoring";

// Initialize monitoring and error tracking
initializeMonitoring();
setupGlobalErrorHandling();

createRoot(document.getElementById("root")!).render(<App />);
  