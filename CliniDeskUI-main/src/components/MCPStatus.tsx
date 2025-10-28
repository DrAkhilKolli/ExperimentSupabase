import { useState, useEffect } from 'react';
import { Badge } from './ui/badge';
import { Button } from './ui/button';
import {
  DropdownMenu,
  DropdownMenuContent,
  DropdownMenuItem,
  DropdownMenuSeparator,
  DropdownMenuTrigger,
} from './ui/dropdown-menu';
import { Activity, Wifi, WifiOff, Database, CheckCircle2, AlertCircle, RefreshCw } from 'lucide-react';

export function MCPStatus() {
  const [mcpConnected, setMcpConnected] = useState(true);
  const [wsConnected, setWsConnected] = useState(true);
  const [resourceCount, setResourceCount] = useState(140);

  // Simulate connection status
  useEffect(() => {
    const interval = setInterval(() => {
      // Simulate occasional disconnection
      if (Math.random() > 0.95) {
        setWsConnected(false);
        setTimeout(() => setWsConnected(true), 2000);
      }
    }, 5000);

    return () => clearInterval(interval);
  }, []);

  const overallStatus = mcpConnected && wsConnected;

  return (
    <DropdownMenu>
      <DropdownMenuTrigger asChild>
        <Button variant="ghost" size="sm" className="gap-2 h-8">
          {overallStatus ? (
            <CheckCircle2 className="h-3 w-3 text-green-500" />
          ) : (
            <AlertCircle className="h-3 w-3 text-amber-500" />
          )}
          <span className="text-xs">MCP</span>
        </Button>
      </DropdownMenuTrigger>
      <DropdownMenuContent align="end" className="w-72">
        <div className="px-2 py-2 space-y-2">
          <div className="flex items-center justify-between">
            <span className="font-medium">Server Status</span>
            <Button variant="ghost" size="icon" className="h-6 w-6">
              <RefreshCw className="h-3 w-3" />
            </Button>
          </div>

          <DropdownMenuSeparator />

          {/* MCP Server */}
          <div className="flex items-start gap-3 py-2">
            <Database className="h-4 w-4 mt-0.5 text-muted-foreground" />
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <span className="text-sm">FHIR MCP Server</span>
                {mcpConnected ? (
                  <Badge variant="default" className="bg-green-500">Connected</Badge>
                ) : (
                  <Badge variant="destructive">Disconnected</Badge>
                )}
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                {resourceCount}+ FHIR resources available
              </p>
            </div>
          </div>

          {/* WebSocket */}
          <div className="flex items-start gap-3 py-2">
            {wsConnected ? (
              <Wifi className="h-4 w-4 mt-0.5 text-muted-foreground" />
            ) : (
              <WifiOff className="h-4 w-4 mt-0.5 text-muted-foreground" />
            )}
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <span className="text-sm">WebSocket</span>
                {wsConnected ? (
                  <Badge variant="default" className="bg-green-500">Connected</Badge>
                ) : (
                  <Badge variant="secondary">Reconnecting...</Badge>
                )}
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                Real-time updates {wsConnected ? 'active' : 'paused'}
              </p>
            </div>
          </div>

          {/* Terminology Service */}
          <div className="flex items-start gap-3 py-2">
            <Activity className="h-4 w-4 mt-0.5 text-muted-foreground" />
            <div className="flex-1">
              <div className="flex items-center justify-between">
                <span className="text-sm">Terminology Service</span>
                <Badge variant="default" className="bg-green-500">Active</Badge>
              </div>
              <p className="text-xs text-muted-foreground mt-1">
                SNOMED CT, LOINC, RxNorm
              </p>
            </div>
          </div>

          <DropdownMenuSeparator />

          <DropdownMenuItem className="text-xs">
            View Server Logs
          </DropdownMenuItem>
          <DropdownMenuItem className="text-xs">
            Configuration
          </DropdownMenuItem>
        </div>
      </DropdownMenuContent>
    </DropdownMenu>
  );
}
