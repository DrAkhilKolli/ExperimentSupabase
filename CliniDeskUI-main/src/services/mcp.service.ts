/**
 * MCP (Model Context Protocol) API Service
 * 
 * Service for interacting with Model Context Protocol server.
 * Manages context and communication with AI models.
 * 
 * @module services/mcp
 */

import { mcpApiClient, ApiResponse } from './api.client';

/**
 * MCP Context Types
 */
export type MCPContextType = 'patient' | 'session' | 'clinical' | 'administrative';

/**
 * MCP Message Role
 */
export type MCPRole = 'system' | 'user' | 'assistant' | 'tool';

/**
 * MCP Message interface
 */
export interface MCPMessage {
  role: MCPRole;
  content: string;
  name?: string;
  metadata?: Record<string, any>;
}

/**
 * MCP Context interface
 */
export interface MCPContext {
  id: string;
  type: MCPContextType;
  data: Record<string, any>;
  metadata?: {
    patientId?: string;
    sessionId?: string;
    timestamp?: string;
    tags?: string[];
  };
}

/**
 * MCP Session interface
 */
export interface MCPSession {
  id: string;
  userId: string;
  context: MCPContext[];
  messages: MCPMessage[];
  createdAt: string;
  updatedAt: string;
  status: 'active' | 'completed' | 'archived';
}

/**
 * MCP Completion Request
 */
export interface MCPCompletionRequest {
  sessionId?: string;
  messages: MCPMessage[];
  context?: MCPContext[];
  temperature?: number;
  maxTokens?: number;
  stream?: boolean;
  tools?: MCPTool[];
}

/**
 * MCP Tool Definition
 */
export interface MCPTool {
  name: string;
  description: string;
  parameters: {
    type: 'object';
    properties: Record<string, any>;
    required?: string[];
  };
}

/**
 * MCP Tool Call
 */
export interface MCPToolCall {
  id: string;
  type: 'function';
  function: {
    name: string;
    arguments: string;
  };
}

/**
 * MCP Completion Response
 */
export interface MCPCompletionResponse {
  id: string;
  sessionId: string;
  message: MCPMessage;
  toolCalls?: MCPToolCall[];
  finishReason: 'stop' | 'length' | 'tool_calls' | 'content_filter';
  usage: {
    promptTokens: number;
    completionTokens: number;
    totalTokens: number;
  };
}

/**
 * MCP Context Update Request
 */
export interface MCPContextUpdate {
  type: MCPContextType;
  data: Record<string, any>;
  metadata?: Record<string, any>;
}

/**
 * MCP API Service class
 */
class MCPService {
  /**
   * Create a new MCP session
   */
  public async createSession(
    userId: string,
    initialContext?: MCPContext[]
  ): Promise<ApiResponse<MCPSession>> {
    return mcpApiClient.post<MCPSession>('/sessions', {
      userId,
      context: initialContext || [],
    });
  }

  /**
   * Get session by ID
   */
  public async getSession(sessionId: string): Promise<ApiResponse<MCPSession>> {
    return mcpApiClient.get<MCPSession>(`/sessions/${sessionId}`);
  }

  /**
   * List user sessions
   */
  public async listSessions(
    userId: string,
    params?: {
      status?: 'active' | 'completed' | 'archived';
      limit?: number;
      offset?: number;
    }
  ): Promise<ApiResponse<{ sessions: MCPSession[]; total: number }>> {
    const queryParams = new URLSearchParams({
      userId,
      ...(params?.status && { status: params.status }),
      ...(params?.limit && { limit: params.limit.toString() }),
      ...(params?.offset && { offset: params.offset.toString() }),
    });

    return mcpApiClient.get(`/sessions?${queryParams.toString()}`);
  }

  /**
   * Update session status
   */
  public async updateSessionStatus(
    sessionId: string,
    status: 'active' | 'completed' | 'archived'
  ): Promise<ApiResponse<MCPSession>> {
    return mcpApiClient.patch<MCPSession>(`/sessions/${sessionId}/status`, { status });
  }

  /**
   * Delete session
   */
  public async deleteSession(sessionId: string): Promise<ApiResponse<void>> {
    return mcpApiClient.delete(`/sessions/${sessionId}`);
  }

  /**
   * Add context to session
   */
  public async addContext(
    sessionId: string,
    context: MCPContextUpdate
  ): Promise<ApiResponse<MCPSession>> {
    return mcpApiClient.post<MCPSession>(`/sessions/${sessionId}/context`, context);
  }

  /**
   * Update context in session
   */
  public async updateContext(
    sessionId: string,
    contextId: string,
    updates: Partial<MCPContextUpdate>
  ): Promise<ApiResponse<MCPSession>> {
    return mcpApiClient.patch<MCPSession>(`/sessions/${sessionId}/context/${contextId}`, updates);
  }

  /**
   * Remove context from session
   */
  public async removeContext(sessionId: string, contextId: string): Promise<ApiResponse<void>> {
    return mcpApiClient.delete(`/sessions/${sessionId}/context/${contextId}`);
  }

  /**
   * Send message and get completion
   */
  public async sendMessage(
    request: MCPCompletionRequest
  ): Promise<ApiResponse<MCPCompletionResponse>> {
    return mcpApiClient.post<MCPCompletionResponse>('/completions', request);
  }

  /**
   * Stream message completion
   */
  public async streamMessage(
    request: MCPCompletionRequest,
    onChunk: (chunk: string) => void
  ): Promise<void> {
    const response = await mcpApiClient.getInstance().post('/completions/stream', request, {
      responseType: 'stream',
      headers: {
        Accept: 'text/event-stream',
      },
    });

    const reader = response.data.getReader();
    const decoder = new TextDecoder();

    while (true) {
      const { done, value } = await reader.read();
      if (done) break;

      const chunk = decoder.decode(value);
      const lines = chunk.split('\n').filter((line) => line.trim() !== '');

      for (const line of lines) {
        if (line.startsWith('data: ')) {
          const data = line.substring(6);
          if (data === '[DONE]') return;

          try {
            const parsed = JSON.parse(data);
            onChunk(parsed.content || '');
          } catch (error) {
            console.error('Error parsing stream chunk:', error);
          }
        }
      }
    }
  }

  /**
   * Execute tool call
   */
  public async executeTool(
    sessionId: string,
    toolCall: MCPToolCall
  ): Promise<ApiResponse<{ result: any }>> {
    return mcpApiClient.post<{ result: any }>(`/sessions/${sessionId}/tools/execute`, {
      toolCall,
    });
  }

  /**
   * Get available tools for session
   */
  public async getAvailableTools(sessionId: string): Promise<ApiResponse<MCPTool[]>> {
    return mcpApiClient.get<MCPTool[]>(`/sessions/${sessionId}/tools`);
  }

  /**
   * Register custom tool
   */
  public async registerTool(sessionId: string, tool: MCPTool): Promise<ApiResponse<MCPTool>> {
    return mcpApiClient.post<MCPTool>(`/sessions/${sessionId}/tools`, tool);
  }

  /**
   * Get session history
   */
  public async getSessionHistory(
    sessionId: string,
    params?: {
      limit?: number;
      offset?: number;
    }
  ): Promise<ApiResponse<{ messages: MCPMessage[]; total: number }>> {
    const queryParams = new URLSearchParams({
      ...(params?.limit && { limit: params.limit.toString() }),
      ...(params?.offset && { offset: params.offset.toString() }),
    });

    const queryString = queryParams.toString();
    const url = queryString
      ? `/sessions/${sessionId}/history?${queryString}`
      : `/sessions/${sessionId}/history`;

    return mcpApiClient.get(url);
  }

  /**
   * Clear session history
   */
  public async clearSessionHistory(sessionId: string): Promise<ApiResponse<void>> {
    return mcpApiClient.delete(`/sessions/${sessionId}/history`);
  }

  /**
   * Export session data
   */
  public async exportSession(
    sessionId: string,
    format: 'json' | 'markdown' | 'pdf'
  ): Promise<ApiResponse<{ url: string }>> {
    return mcpApiClient.post<{ url: string }>(`/sessions/${sessionId}/export`, { format });
  }

  /**
   * Search across sessions
   */
  public async searchSessions(
    userId: string,
    query: string,
    params?: {
      contextType?: MCPContextType;
      dateFrom?: string;
      dateTo?: string;
      limit?: number;
    }
  ): Promise<ApiResponse<{ sessions: MCPSession[]; total: number }>> {
    const queryParams = new URLSearchParams({
      userId,
      query,
      ...(params?.contextType && { contextType: params.contextType }),
      ...(params?.dateFrom && { dateFrom: params.dateFrom }),
      ...(params?.dateTo && { dateTo: params.dateTo }),
      ...(params?.limit && { limit: params.limit.toString() }),
    });

    return mcpApiClient.get(`/sessions/search?${queryParams.toString()}`);
  }

  /**
   * Get session analytics
   */
  public async getSessionAnalytics(
    sessionId: string
  ): Promise<
    ApiResponse<{
      totalMessages: number;
      totalTokens: number;
      averageResponseTime: number;
      toolCallsCount: number;
      contextUpdates: number;
    }>
  > {
    return mcpApiClient.get(`/sessions/${sessionId}/analytics`);
  }
}

// Export singleton instance
export const mcpService = new MCPService();
export default mcpService;
