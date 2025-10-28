/**
 * AI Agent API Service
 * 
 * Service for LangChain AI agent integration.
 * Provides intelligent assistance for healthcare workflows.
 * 
 * @module services/ai-agent
 */

import { aiApiClient, ApiResponse } from './api.client';

/**
 * AI Agent Types
 */
export type AIAgentType = 
  | 'diagnostic_assistant'
  | 'clinical_documentation'
  | 'patient_education'
  | 'medical_coding'
  | 'drug_interaction'
  | 'treatment_planning';

/**
 * AI Message interface
 */
export interface AIMessage {
  role: 'system' | 'user' | 'assistant';
  content: string;
  metadata?: Record<string, any>;
}

/**
 * AI Agent Configuration
 */
export interface AIAgentConfig {
  type: AIAgentType;
  model?: string;
  temperature?: number;
  maxTokens?: number;
  topP?: number;
  frequencyPenalty?: number;
  presencePenalty?: number;
}

/**
 * AI Chain Request
 */
export interface AIChainRequest {
  agentType: AIAgentType;
  input: string;
  context?: Record<string, any>;
  history?: AIMessage[];
  config?: Partial<AIAgentConfig>;
}

/**
 * AI Chain Response
 */
export interface AIChainResponse {
  output: string;
  intermediateSteps?: Array<{
    action: string;
    observation: string;
  }>;
  metadata?: {
    tokensUsed: number;
    executionTime: number;
    sources?: string[];
  };
}

/**
 * Diagnostic Suggestion
 */
export interface DiagnosticSuggestion {
  condition: string;
  icd10Code: string;
  confidence: number;
  reasoning: string;
  supportingEvidence: string[];
  recommendedTests?: string[];
}

/**
 * Clinical Documentation
 */
export interface ClinicalDocumentation {
  chiefComplaint: string;
  historyOfPresentIllness: string;
  assessment: string;
  plan: string;
  soap?: {
    subjective: string;
    objective: string;
    assessment: string;
    plan: string;
  };
}

/**
 * Drug Interaction Analysis
 */
export interface DrugInteractionAnalysis {
  severity: 'none' | 'minor' | 'moderate' | 'major' | 'contraindicated';
  interactions: Array<{
    drug1: string;
    drug2: string;
    description: string;
    severity: string;
    recommendations: string;
  }>;
  safeAlternatives?: string[];
}

/**
 * Medical Coding Result
 */
export interface MedicalCodingResult {
  icd10Codes: Array<{
    code: string;
    description: string;
    confidence: number;
  }>;
  cptCodes?: Array<{
    code: string;
    description: string;
    confidence: number;
  }>;
  hcpcsCodes?: Array<{
    code: string;
    description: string;
    confidence: number;
  }>;
}

/**
 * Patient Education Material
 */
export interface PatientEducationMaterial {
  title: string;
  content: string;
  readingLevel: 'elementary' | 'middle_school' | 'high_school' | 'college';
  topics: string[];
  resources?: Array<{
    title: string;
    url: string;
    type: 'article' | 'video' | 'infographic';
  }>;
}

/**
 * Treatment Plan
 */
export interface TreatmentPlan {
  diagnosis: string;
  goals: string[];
  interventions: Array<{
    type: 'medication' | 'therapy' | 'lifestyle' | 'procedure';
    description: string;
    frequency?: string;
    duration?: string;
    priority: 'high' | 'medium' | 'low';
  }>;
  followUp: string;
  patientInstructions: string;
}

/**
 * AI Agent API Service class
 */
class AIAgentService {
  /**
   * Execute AI chain with LangChain agent
   */
  public async executeChain(request: AIChainRequest): Promise<ApiResponse<AIChainResponse>> {
    return aiApiClient.post<AIChainResponse>('/chain/execute', request);
  }

  /**
   * Stream AI chain execution
   */
  public async streamChain(
    request: AIChainRequest,
    onChunk: (chunk: string) => void
  ): Promise<void> {
    const response = await aiApiClient.getInstance().post('/chain/stream', request, {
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
   * Get diagnostic suggestions
   */
  public async getDiagnosticSuggestions(
    symptoms: string[],
    patientHistory?: Record<string, any>
  ): Promise<ApiResponse<DiagnosticSuggestion[]>> {
    return aiApiClient.post<DiagnosticSuggestion[]>('/agents/diagnostic/suggest', {
      symptoms,
      patientHistory,
    });
  }

  /**
   * Generate clinical documentation
   */
  public async generateClinicalDocumentation(
    encounter: {
      patientComplaint: string;
      symptoms: string[];
      physicalExam?: string;
      labResults?: Record<string, any>;
      diagnosis?: string;
    }
  ): Promise<ApiResponse<ClinicalDocumentation>> {
    return aiApiClient.post<ClinicalDocumentation>(
      '/agents/clinical-documentation/generate',
      encounter
    );
  }

  /**
   * Analyze drug interactions
   */
  public async analyzeDrugInteractions(
    medications: Array<{ name: string; dosage?: string; frequency?: string }>
  ): Promise<ApiResponse<DrugInteractionAnalysis>> {
    return aiApiClient.post<DrugInteractionAnalysis>('/agents/drug-interaction/analyze', {
      medications,
    });
  }

  /**
   * Generate medical codes
   */
  public async generateMedicalCodes(
    clinicalText: string,
    codeTypes?: ('icd10' | 'cpt' | 'hcpcs')[]
  ): Promise<ApiResponse<MedicalCodingResult>> {
    return aiApiClient.post<MedicalCodingResult>('/agents/medical-coding/generate', {
      clinicalText,
      codeTypes: codeTypes || ['icd10'],
    });
  }

  /**
   * Generate patient education material
   */
  public async generatePatientEducation(
    condition: string,
    readingLevel: 'elementary' | 'middle_school' | 'high_school' | 'college' = 'middle_school'
  ): Promise<ApiResponse<PatientEducationMaterial>> {
    return aiApiClient.post<PatientEducationMaterial>('/agents/patient-education/generate', {
      condition,
      readingLevel,
    });
  }

  /**
   * Create treatment plan
   */
  public async createTreatmentPlan(
    diagnosis: string,
    patientProfile: {
      age: number;
      gender: string;
      conditions?: string[];
      medications?: string[];
      allergies?: string[];
    }
  ): Promise<ApiResponse<TreatmentPlan>> {
    return aiApiClient.post<TreatmentPlan>('/agents/treatment-planning/create', {
      diagnosis,
      patientProfile,
    });
  }

  /**
   * Ask general medical question
   */
  public async askMedicalQuestion(
    question: string,
    context?: Record<string, any>
  ): Promise<ApiResponse<{ answer: string; sources?: string[] }>> {
    return aiApiClient.post('/agents/qa/ask', {
      question,
      context,
    });
  }

  /**
   * Summarize medical text
   */
  public async summarizeMedicalText(
    text: string,
    maxLength?: number
  ): Promise<ApiResponse<{ summary: string }>> {
    return aiApiClient.post('/agents/summarization/summarize', {
      text,
      maxLength: maxLength || 200,
    });
  }

  /**
   * Extract entities from medical text
   */
  public async extractMedicalEntities(
    text: string
  ): Promise<
    ApiResponse<{
      conditions: string[];
      medications: string[];
      symptoms: string[];
      procedures: string[];
      anatomicalSites: string[];
    }>
  > {
    return aiApiClient.post('/agents/ner/extract', { text });
  }

  /**
   * Get differential diagnosis
   */
  public async getDifferentialDiagnosis(
    chiefComplaint: string,
    symptoms: string[],
    vitalSigns?: Record<string, any>,
    labResults?: Record<string, any>
  ): Promise<
    ApiResponse<
      Array<{
        diagnosis: string;
        probability: number;
        supportingFindings: string[];
        contradictingFindings: string[];
        nextSteps: string[];
      }>
    >
  > {
    return aiApiClient.post('/agents/diagnostic/differential', {
      chiefComplaint,
      symptoms,
      vitalSigns,
      labResults,
    });
  }

  /**
   * Validate clinical decision
   */
  public async validateClinicalDecision(
    decision: {
      diagnosis: string;
      treatment: string;
      patientProfile: Record<string, any>;
    }
  ): Promise<
    ApiResponse<{
      isValid: boolean;
      warnings: string[];
      contraindications: string[];
      recommendations: string[];
    }>
  > {
    return aiApiClient.post('/agents/clinical-validation/validate', decision);
  }

  /**
   * Generate clinical trial recommendations
   */
  public async getClinicalTrialRecommendations(
    diagnosis: string,
    patientCriteria: Record<string, any>
  ): Promise<
    ApiResponse<
      Array<{
        trialId: string;
        title: string;
        phase: string;
        eligibility: string;
        matchScore: number;
        location: string;
      }>
    >
  > {
    return aiApiClient.post('/agents/clinical-trials/recommend', {
      diagnosis,
      patientCriteria,
    });
  }

  /**
   * Get medication alternatives
   */
  public async getMedicationAlternatives(
    medication: string,
    reason?: 'allergy' | 'interaction' | 'cost' | 'availability'
  ): Promise<
    ApiResponse<
      Array<{
        medication: string;
        similarity: number;
        advantages: string[];
        disadvantages: string[];
        costComparison: string;
      }>
    >
  > {
    return aiApiClient.post('/agents/medication/alternatives', {
      medication,
      reason,
    });
  }

  /**
   * Predict patient risk
   */
  public async predictPatientRisk(
    patientData: Record<string, any>,
    riskType: 'readmission' | 'complication' | 'deterioration'
  ): Promise<
    ApiResponse<{
      riskScore: number;
      riskLevel: 'low' | 'medium' | 'high' | 'critical';
      riskFactors: Array<{
        factor: string;
        contribution: number;
      }>;
      recommendations: string[];
    }>
  > {
    return aiApiClient.post('/agents/risk-prediction/predict', {
      patientData,
      riskType,
    });
  }

  /**
   * Get agent health status
   */
  public async getAgentHealth(): Promise<
    ApiResponse<{
      status: 'healthy' | 'degraded' | 'unavailable';
      agents: Record<
        AIAgentType,
        {
          available: boolean;
          responseTime: number;
          errorRate: number;
        }
      >;
    }>
  > {
    return aiApiClient.get('/agents/health');
  }
}

// Export singleton instance
export const aiAgentService = new AIAgentService();
export default aiAgentService;
