// Patient data response generator for different FHIR resource types
export function generatePatientDataResponse(input: string): string {
  const lowerInput = input.toLowerCase();
  
  if (lowerInput.includes('patient information') || lowerInput.includes('patient info')) {
    return `Here is the patient's demographic information:

**Name:** John Doe
**Date of Birth:** March 15, 1975 (48 years old)
**Gender:** Male
**MRN:** MRN-001234
**Contact:** (555) 123-4567
**Address:** 123 Main Street, Springfield, IL 62701
**Emergency Contact:** Jane Doe (Spouse) - (555) 123-4568

**Insurance:**
Primary: Blue Cross Blue Shield
Policy #: BC123456789

Would you like me to update any of this information?`;
  }
  
  if (lowerInput.includes('medication') || lowerInput.includes('prescription')) {
    return `Based on the patient's current records, they are on the following medications:

1. **Metformin 500mg** - Take 1 tablet by mouth twice daily with meals
   - Indication: Type 2 Diabetes
   - Last filled: 2 weeks ago

2. **Lisinopril 10mg** - Take 1 tablet by mouth once daily
   - Indication: Hypertension
   - Last filled: 2 weeks ago

3. **Atorvastatin 20mg** - Take 1 tablet by mouth once daily at bedtime
   - Indication: Hyperlipidemia
   - Last filled: 2 weeks ago

All medications are being taken as prescribed. Would you like me to create a new prescription or modify existing ones?`;
  }
  
  if (lowerInput.includes('condition') || lowerInput.includes('diagnosis')) {
    return `The patient has the following active conditions:

1. **Type 2 Diabetes Mellitus (E11.9)**
   - Diagnosed: 2018
   - Status: Well-controlled
   - Latest HbA1c: 6.8% (Target: <7%)

2. **Essential Hypertension (I10)**
   - Diagnosed: 2019
   - Status: Controlled on medication
   - Latest BP: 128/82 mmHg

3. **Hyperlipidemia (E78.5)**
   - Diagnosed: 2020
   - Status: Managed with statin therapy
   - Latest LDL: 95 mg/dL

All conditions are currently stable with ongoing medication management.`;
  }

  if (lowerInput.includes('allerg')) {
    return `The patient has the following documented allergies:

1. **Penicillin**
   - Reaction: Severe rash, hives
   - Severity: High
   - Onset: Childhood

2. **Peanuts**
   - Reaction: Anaphylaxis
   - Severity: Life-threatening
   - Carries EpiPen

⚠️ All prescribers and care team members have been notified. Alternative antibiotics are documented in the care plan.`;
  }
  
  if (lowerInput.includes('observation') || lowerInput.includes('vitals') || lowerInput.includes('lab')) {
    return `Recent observations and lab results:

**Vital Signs (Today):**
• Blood Pressure: 128/82 mmHg (Good control)
• Heart Rate: 72 bpm
• Temperature: 98.6°F
• Respiratory Rate: 16/min
• O2 Saturation: 98% on room air

**Recent Labs:**
• Blood Glucose (Fasting): 112 mg/dL
• HbA1c: 6.8% (Target: <7%)
• Total Cholesterol: 165 mg/dL
• LDL: 95 mg/dL
• HDL: 48 mg/dL
• Triglycerides: 110 mg/dL

**Physical Measurements:**
• Weight: 185 lbs
• Height: 5'10"
• BMI: 26.5 (Overweight)

All values are within acceptable ranges for the patient's conditions.`;
  }

  if (lowerInput.includes('immunization')) {
    return `Immunization history for this patient:

**Up to Date:**
✓ Influenza (Annual) - Last: Oct 2023
✓ Tdap - Last: 2020
✓ COVID-19 - Moderna Booster, Sept 2023
✓ Pneumococcal (PPSV23) - 2022

**Due Soon:**
⚠️ Annual Flu Shot - Due Oct 2024

**Not Documented:**
• Shingles (Shingrix) - Recommended for age 50+
• Hepatitis B series

Would you like to schedule any immunizations?`;
  }

  if (lowerInput.includes('procedure')) {
    return `Recent procedures and surgical history:

**Recent Procedures:**
1. **Colonoscopy** - Jan 2023
   - Finding: 2 benign polyps removed
   - Follow-up: Repeat in 5 years

2. **Stress Test (Cardiac)** - Aug 2022
   - Result: Normal, no ischemia detected
   - EF: 60%

**Surgical History:**
• Appendectomy - 1995
• Arthroscopic knee surgery (Left) - 2015

No complications reported from any procedures.`;
  }

  if (lowerInput.includes('care plan')) {
    return `Active care plans for this patient:

**Diabetes Management Plan**
• Self-monitor blood glucose twice daily
• HbA1c checks every 3 months
• Annual diabetic eye exam
• Annual foot exam
• Continue current medication regimen

**Hypertension Management**
• Home BP monitoring weekly
• Reduce sodium intake (<2000mg/day)
• Regular exercise (30 min, 5x/week)
• BP checks at all visits

**Lifestyle Modifications**
• Weight loss goal: 10-15 lbs
• Mediterranean diet recommended
• Smoking cessation (if applicable)
• Limit alcohol consumption

Next follow-up: 3 months`;
  }

  if (lowerInput.includes('encounter')) {
    return `Recent encounter history:

1. **Office Visit** - Jan 15, 2024
   - Type: Follow-up
   - Chief Complaint: Diabetes follow-up
   - Duration: 30 minutes

2. **Telehealth Visit** - Dec 10, 2023
   - Type: Check-in
   - Chief Complaint: BP monitoring
   - Duration: 15 minutes

3. **Annual Physical** - Nov 5, 2023
   - Type: Preventive care
   - All screenings completed
   - Duration: 45 minutes

Total encounters this year: 8`;
  }

  if (lowerInput.includes('care team') || lowerInput.includes('provider') || lowerInput.includes('organization')) {
    return `Current care team members:

**Primary Care:**
• Dr. Sarah Johnson, MD - Primary Care Physician
  Phone: (555) 123-4500

**Specialists:**
• Dr. Michael Chen, MD - Endocrinologist (Diabetes)
  Phone: (555) 123-4501
• Dr. Emily Rodriguez, MD - Cardiologist
  Phone: (555) 123-4502

**Support Staff:**
• Lisa Brown, RN - Care Coordinator
  Phone: (555) 123-4503
• Tom Wilson, PharmD - Clinical Pharmacist
  Phone: (555) 123-4504

All team members have access to the shared care plan.`;
  }

  if (lowerInput.includes('document')) {
    return `Clinical documents for this patient:

**Recent Documents:**
1. **Discharge Summary** - Jan 20, 2024
   - Hospital stay for pneumonia
   - Status: Fully recovered

2. **Lab Report** - Jan 10, 2024
   - Comprehensive metabolic panel
   - All values within normal limits

3. **Imaging Report** - Dec 2023
   - Chest X-ray
   - Result: Clear

4. **Consult Note** - Nov 2023
   - Endocrinology consultation
   - Diabetes management recommendations

All documents are available in the patient portal.`;
  }
  
  return `I understand you're asking about the patient's care. I have access to their complete FHIR records including medications, conditions, observations, allergies, immunizations, and care plans. How can I assist you with their care today?`;
}
