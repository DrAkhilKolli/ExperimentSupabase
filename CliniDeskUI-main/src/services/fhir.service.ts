/**
 * FHIR API Service
 * 
 * Service for IBM FHIR server integration using FHIR R4 standard.
 * Provides type-safe methods for common FHIR operations.
 * 
 * @module services/fhir
 */

import { fhirApiClient, ApiResponse } from './api.client';

/**
 * FHIR Resource Types
 */
export type FHIRResourceType =
  | 'Patient'
  | 'Practitioner'
  | 'Observation'
  | 'Condition'
  | 'Medication'
  | 'MedicationRequest'
  | 'Appointment'
  | 'Encounter'
  | 'DiagnosticReport'
  | 'AllergyIntolerance'
  | 'Immunization'
  | 'Procedure'
  | 'CarePlan';

/**
 * FHIR Bundle Type
 */
export interface FHIRBundle<T = any> {
  resourceType: 'Bundle';
  type: 'searchset' | 'collection' | 'transaction' | 'batch';
  total?: number;
  link?: Array<{
    relation: string;
    url: string;
  }>;
  entry?: Array<{
    fullUrl?: string;
    resource: T;
    search?: {
      mode: 'match' | 'include';
      score?: number;
    };
  }>;
}

/**
 * FHIR Patient Resource
 */
export interface FHIRPatient {
  resourceType: 'Patient';
  id?: string;
  meta?: {
    versionId?: string;
    lastUpdated?: string;
  };
  identifier?: Array<{
    use?: string;
    system?: string;
    value?: string;
  }>;
  active?: boolean;
  name?: Array<{
    use?: string;
    family?: string;
    given?: string[];
    prefix?: string[];
    suffix?: string[];
  }>;
  telecom?: Array<{
    system?: 'phone' | 'email' | 'fax' | 'pager' | 'url' | 'sms' | 'other';
    value?: string;
    use?: 'home' | 'work' | 'temp' | 'old' | 'mobile';
  }>;
  gender?: 'male' | 'female' | 'other' | 'unknown';
  birthDate?: string;
  address?: Array<{
    use?: 'home' | 'work' | 'temp' | 'old' | 'billing';
    type?: 'postal' | 'physical' | 'both';
    line?: string[];
    city?: string;
    state?: string;
    postalCode?: string;
    country?: string;
  }>;
  maritalStatus?: {
    coding?: Array<{
      system?: string;
      code?: string;
      display?: string;
    }>;
  };
  contact?: Array<{
    relationship?: Array<{
      coding?: Array<{
        system?: string;
        code?: string;
      }>;
    }>;
    name?: {
      family?: string;
      given?: string[];
    };
    telecom?: Array<{
      system?: string;
      value?: string;
    }>;
  }>;
}

/**
 * FHIR Observation Resource
 */
export interface FHIRObservation {
  resourceType: 'Observation';
  id?: string;
  status: 'registered' | 'preliminary' | 'final' | 'amended' | 'corrected' | 'cancelled';
  code: {
    coding?: Array<{
      system?: string;
      code?: string;
      display?: string;
    }>;
    text?: string;
  };
  subject: {
    reference: string;
    display?: string;
  };
  effectiveDateTime?: string;
  valueQuantity?: {
    value?: number;
    unit?: string;
    system?: string;
    code?: string;
  };
  valueString?: string;
  valueBoolean?: boolean;
  interpretation?: Array<{
    coding?: Array<{
      system?: string;
      code?: string;
      display?: string;
    }>;
  }>;
}

/**
 * FHIR Condition Resource
 */
export interface FHIRCondition {
  resourceType: 'Condition';
  id?: string;
  clinicalStatus?: {
    coding?: Array<{
      system?: string;
      code?: string;
    }>;
  };
  verificationStatus?: {
    coding?: Array<{
      system?: string;
      code?: string;
    }>;
  };
  code?: {
    coding?: Array<{
      system?: string;
      code?: string;
      display?: string;
    }>;
    text?: string;
  };
  subject: {
    reference: string;
  };
  onsetDateTime?: string;
  recordedDate?: string;
}

/**
 * FHIR Appointment Resource
 */
export interface FHIRAppointment {
  resourceType: 'Appointment';
  id?: string;
  status: 'proposed' | 'pending' | 'booked' | 'arrived' | 'fulfilled' | 'cancelled' | 'noshow';
  appointmentType?: {
    coding?: Array<{
      system?: string;
      code?: string;
      display?: string;
    }>;
  };
  description?: string;
  start?: string;
  end?: string;
  participant: Array<{
    actor?: {
      reference: string;
      display?: string;
    };
    required?: 'required' | 'optional' | 'information-only';
    status: 'accepted' | 'declined' | 'tentative' | 'needs-action';
  }>;
}

/**
 * Search parameters for FHIR queries
 */
export interface FHIRSearchParams {
  _count?: number;
  _page?: number;
  _sort?: string;
  _include?: string[];
  _revinclude?: string[];
  [key: string]: any;
}

/**
 * FHIR API Service class
 */
class FHIRService {
  /**
   * Search for FHIR resources
   */
  public async search<T = any>(
    resourceType: FHIRResourceType,
    params?: FHIRSearchParams
  ): Promise<ApiResponse<FHIRBundle<T>>> {
    const queryParams = new URLSearchParams();

    if (params) {
      Object.entries(params).forEach(([key, value]) => {
        if (Array.isArray(value)) {
          value.forEach((v) => queryParams.append(key, v));
        } else if (value !== undefined && value !== null) {
          queryParams.append(key, String(value));
        }
      });
    }

    const queryString = queryParams.toString();
    const url = queryString ? `/${resourceType}?${queryString}` : `/${resourceType}`;

    return fhirApiClient.get<FHIRBundle<T>>(url);
  }

  /**
   * Read a specific FHIR resource by ID
   */
  public async read<T = any>(
    resourceType: FHIRResourceType,
    id: string
  ): Promise<ApiResponse<T>> {
    return fhirApiClient.get<T>(`/${resourceType}/${id}`);
  }

  /**
   * Create a new FHIR resource
   */
  public async create<T = any>(
    resourceType: FHIRResourceType,
    resource: any
  ): Promise<ApiResponse<T>> {
    return fhirApiClient.post<T>(`/${resourceType}`, resource);
  }

  /**
   * Update an existing FHIR resource
   */
  public async update<T = any>(
    resourceType: FHIRResourceType,
    id: string,
    resource: any
  ): Promise<ApiResponse<T>> {
    return fhirApiClient.put<T>(`/${resourceType}/${id}`, resource);
  }

  /**
   * Delete a FHIR resource
   */
  public async delete(resourceType: FHIRResourceType, id: string): Promise<ApiResponse<void>> {
    return fhirApiClient.delete(`/${resourceType}/${id}`);
  }

  /**
   * Get patient by ID
   */
  public async getPatient(patientId: string): Promise<ApiResponse<FHIRPatient>> {
    return this.read<FHIRPatient>('Patient', patientId);
  }

  /**
   * Search patients
   */
  public async searchPatients(
    params?: FHIRSearchParams
  ): Promise<ApiResponse<FHIRBundle<FHIRPatient>>> {
    return this.search<FHIRPatient>('Patient', params);
  }

  /**
   * Create patient
   */
  public async createPatient(patient: FHIRPatient): Promise<ApiResponse<FHIRPatient>> {
    return this.create<FHIRPatient>('Patient', patient);
  }

  /**
   * Update patient
   */
  public async updatePatient(
    patientId: string,
    patient: FHIRPatient
  ): Promise<ApiResponse<FHIRPatient>> {
    return this.update<FHIRPatient>('Patient', patientId, patient);
  }

  /**
   * Get observations for a patient
   */
  public async getPatientObservations(
    patientId: string,
    params?: FHIRSearchParams
  ): Promise<ApiResponse<FHIRBundle<FHIRObservation>>> {
    return this.search<FHIRObservation>('Observation', {
      subject: `Patient/${patientId}`,
      ...params,
    });
  }

  /**
   * Create observation
   */
  public async createObservation(
    observation: FHIRObservation
  ): Promise<ApiResponse<FHIRObservation>> {
    return this.create<FHIRObservation>('Observation', observation);
  }

  /**
   * Get conditions for a patient
   */
  public async getPatientConditions(
    patientId: string,
    params?: FHIRSearchParams
  ): Promise<ApiResponse<FHIRBundle<FHIRCondition>>> {
    return this.search<FHIRCondition>('Condition', {
      subject: `Patient/${patientId}`,
      ...params,
    });
  }

  /**
   * Create condition
   */
  public async createCondition(condition: FHIRCondition): Promise<ApiResponse<FHIRCondition>> {
    return this.create<FHIRCondition>('Condition', condition);
  }

  /**
   * Get appointments for a patient
   */
  public async getPatientAppointments(
    patientId: string,
    params?: FHIRSearchParams
  ): Promise<ApiResponse<FHIRBundle<FHIRAppointment>>> {
    return this.search<FHIRAppointment>('Appointment', {
      actor: `Patient/${patientId}`,
      ...params,
    });
  }

  /**
   * Create appointment
   */
  public async createAppointment(
    appointment: FHIRAppointment
  ): Promise<ApiResponse<FHIRAppointment>> {
    return this.create<FHIRAppointment>('Appointment', appointment);
  }

  /**
   * Update appointment
   */
  public async updateAppointment(
    appointmentId: string,
    appointment: FHIRAppointment
  ): Promise<ApiResponse<FHIRAppointment>> {
    return this.update<FHIRAppointment>('Appointment', appointmentId, appointment);
  }

  /**
   * Get patient everything (comprehensive patient record)
   */
  public async getPatientEverything(patientId: string): Promise<ApiResponse<FHIRBundle>> {
    return fhirApiClient.get<FHIRBundle>(`/Patient/${patientId}/$everything`);
  }

  /**
   * Execute a FHIR operation
   */
  public async executeOperation<T = any>(
    operation: string,
    params?: any
  ): Promise<ApiResponse<T>> {
    return fhirApiClient.post<T>(operation, params);
  }
}

// Export singleton instance
export const fhirService = new FHIRService();
export default fhirService;
