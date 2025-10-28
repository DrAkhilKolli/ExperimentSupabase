import { Alert, AlertDescription, AlertTitle } from './ui/alert';
import { Button } from './ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from './ui/card';
import { AlertCircle, RefreshCw, Settings } from 'lucide-react';

interface KeycloakErrorPageProps {
  error: string;
  onRetry?: () => void;
}

export function KeycloakErrorPage({ error, onRetry }: KeycloakErrorPageProps) {
  const keycloakUrl = import.meta.env.VITE_KEYCLOAK_URL;
  const realm = import.meta.env.VITE_KEYCLOAK_REALM;

  const switchToDemoMode = () => {
    console.log('💡 To switch to demo mode:');
    console.log('   1. Run: cp .env.local.demo .env.local');
    console.log('   2. Restart the dev server');
    alert('Check console for instructions to switch to demo mode');
  };

  return (
    <div className="min-h-screen flex items-center justify-center bg-gradient-to-br from-red-50 to-orange-100 dark:from-gray-900 dark:to-gray-800 p-4">
      <Card className="w-full max-w-2xl">
        <CardHeader className="space-y-1 text-center">
          <div className="flex justify-center mb-4">
            <div className="h-16 w-16 rounded-full bg-destructive/10 flex items-center justify-center">
              <AlertCircle className="h-8 w-8 text-destructive" />
            </div>
          </div>
          <CardTitle className="text-2xl">Authentication Service Unavailable</CardTitle>
          <CardDescription>
            Cannot connect to Keycloak authentication server
          </CardDescription>
        </CardHeader>

        <CardContent className="space-y-4">
          <Alert variant="destructive">
            <AlertCircle className="h-4 w-4" />
            <AlertTitle>Connection Error</AlertTitle>
            <AlertDescription className="mt-2">
              {error}
            </AlertDescription>
          </Alert>

          <div className="space-y-2">
            <h3 className="font-semibold text-sm">Possible Issues:</h3>
            <ul className="list-disc list-inside space-y-1 text-sm text-muted-foreground">
              <li>Keycloak server is not running or not accessible</li>
              <li>CORS is not configured to allow <code className="text-xs bg-muted px-1 py-0.5 rounded">{window.location.origin}</code></li>
              <li>Network connection issues</li>
              <li>Incorrect Keycloak configuration</li>
            </ul>
          </div>

          <div className="space-y-2">
            <h3 className="font-semibold text-sm">Configuration:</h3>
            <div className="bg-muted p-3 rounded-md space-y-1 text-xs font-mono">
              <div><span className="text-muted-foreground">Server:</span> {keycloakUrl}</div>
              <div><span className="text-muted-foreground">Realm:</span> {realm}</div>
              <div><span className="text-muted-foreground">Origin:</span> {window.location.origin}</div>
            </div>
          </div>

          <Alert>
            <Settings className="h-4 w-4" />
            <AlertTitle>Development Tip</AlertTitle>
            <AlertDescription className="mt-2">
              For development without Keycloak, use <strong>Demo Mode</strong>:
              <pre className="mt-2 p-2 bg-muted rounded text-xs overflow-x-auto">
                cp .env.local.demo .env.local{'\n'}
                npm run dev
              </pre>
            </AlertDescription>
          </Alert>

          <div className="flex gap-2 pt-4">
            {onRetry && (
              <Button onClick={onRetry} className="flex-1">
                <RefreshCw className="mr-2 h-4 w-4" />
                Retry Connection
              </Button>
            )}
            <Button onClick={switchToDemoMode} variant="outline" className="flex-1">
              <Settings className="mr-2 h-4 w-4" />
              Demo Mode Info
            </Button>
          </div>

          <div className="text-center text-xs text-muted-foreground pt-2">
            Check browser console for detailed error information
          </div>
        </CardContent>
      </Card>
    </div>
  );
}
