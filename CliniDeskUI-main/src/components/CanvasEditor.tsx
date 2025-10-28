import { useState, useEffect } from 'react';
import { Sheet, SheetContent, SheetHeader, SheetTitle, SheetDescription } from './ui/sheet';
import { Button } from './ui/button';
import { Input } from './ui/input';
import { Label } from './ui/label';
import { Textarea } from './ui/textarea';
import { Select, SelectContent, SelectItem, SelectTrigger, SelectValue } from './ui/select';
import { Tabs, TabsContent, TabsList, TabsTrigger } from './ui/tabs';
import { Save, X, Code } from 'lucide-react';
import { toast } from 'sonner@2.0.3';

interface CanvasEditorProps {
  open: boolean;
  onClose: () => void;
  resource: { id: string; type: string; data: any } | null;
}

export function CanvasEditor({ open, onClose, resource }: CanvasEditorProps) {
  const [editMode, setEditMode] = useState<'form' | 'json'>('form');
  const [formData, setFormData] = useState<any>({});
  const [jsonData, setJsonData] = useState('');

  useEffect(() => {
    if (resource) {
      setFormData(resource.data);
      setJsonData(JSON.stringify(resource.data, null, 2));
    }
  }, [resource]);

  const handleSave = () => {
    try {
      // In a real app, this would update the FHIR resource via the MCP server
      toast.success('Resource updated successfully');
      onClose();
    } catch (error) {
      toast.error('Failed to update resource');
    }
  };

  const handleJsonChange = (value: string) => {
    setJsonData(value);
    try {
      const parsed = JSON.parse(value);
      setFormData(parsed);
    } catch (e) {
      // Invalid JSON, don't update formData
    }
  };

  if (!resource) return null;

  return (
    <Sheet open={open} onOpenChange={onClose}>
      <SheetContent side="right" className="w-full sm:max-w-2xl overflow-auto">
        <SheetHeader>
          <SheetTitle>Edit {resource.type}</SheetTitle>
          <SheetDescription>
            Make changes to the FHIR resource. Click save when you're done.
          </SheetDescription>
        </SheetHeader>

        <Tabs value={editMode} onValueChange={(v) => setEditMode(v as 'form' | 'json')} className="mt-6">
          <TabsList className="grid w-full grid-cols-2">
            <TabsTrigger value="form">Form Editor</TabsTrigger>
            <TabsTrigger value="json">JSON Editor</TabsTrigger>
          </TabsList>

          <TabsContent value="form" className="space-y-4 mt-4">
            {resource.type === 'Medication' && (
              <MedicationForm data={formData} onChange={setFormData} />
            )}
            {resource.type === 'Condition' && (
              <ConditionForm data={formData} onChange={setFormData} />
            )}
            {resource.type === 'Observation' && (
              <ObservationForm data={formData} onChange={setFormData} />
            )}
          </TabsContent>

          <TabsContent value="json" className="mt-4">
            <div className="space-y-2">
              <div className="flex items-center gap-2 text-muted-foreground">
                <Code className="h-4 w-4" />
                <span>Edit raw FHIR JSON</span>
              </div>
              <Textarea
                value={jsonData}
                onChange={(e) => handleJsonChange(e.target.value)}
                className="font-mono min-h-[500px] bg-input-background"
                placeholder="FHIR JSON..."
              />
            </div>
          </TabsContent>
        </Tabs>

        <div className="flex gap-2 mt-6 pt-6 border-t">
          <Button onClick={handleSave} className="flex-1">
            <Save className="h-4 w-4 mr-2" />
            Save Changes
          </Button>
          <Button onClick={onClose} variant="outline">
            <X className="h-4 w-4 mr-2" />
            Cancel
          </Button>
        </div>
      </SheetContent>
    </Sheet>
  );
}

function MedicationForm({ data, onChange }: { data: any; onChange: (data: any) => void }) {
  const medication = data.medicationCodeableConcept?.text || '';
  const dosage = data.dosageInstruction?.[0]?.text || '';
  const dose = data.dosageInstruction?.[0]?.doseAndRate?.[0]?.doseQuantity?.value || '';
  const unit = data.dosageInstruction?.[0]?.doseAndRate?.[0]?.doseQuantity?.unit || '';
  const frequency = data.dosageInstruction?.[0]?.timing?.repeat?.frequency || '';

  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="medication">Medication Name</Label>
        <Input
          id="medication"
          value={medication}
          onChange={(e) => onChange({
            ...data,
            medicationCodeableConcept: {
              ...data.medicationCodeableConcept,
              text: e.target.value,
            },
          })}
          className="bg-input-background"
        />
      </div>

      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="dose">Dose</Label>
          <Input
            id="dose"
            type="number"
            value={dose}
            onChange={(e) => onChange({
              ...data,
              dosageInstruction: [{
                ...data.dosageInstruction?.[0],
                doseAndRate: [{
                  ...data.dosageInstruction?.[0]?.doseAndRate?.[0],
                  doseQuantity: {
                    ...data.dosageInstruction?.[0]?.doseAndRate?.[0]?.doseQuantity,
                    value: parseFloat(e.target.value),
                  },
                }],
              }],
            })}
            className="bg-input-background"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="unit">Unit</Label>
          <Select value={unit} onValueChange={(value) => onChange({
            ...data,
            dosageInstruction: [{
              ...data.dosageInstruction?.[0],
              doseAndRate: [{
                ...data.dosageInstruction?.[0]?.doseAndRate?.[0],
                doseQuantity: {
                  ...data.dosageInstruction?.[0]?.doseAndRate?.[0]?.doseQuantity,
                  unit: value,
                },
              }],
            }],
          })}>
            <SelectTrigger className="bg-input-background">
              <SelectValue />
            </SelectTrigger>
            <SelectContent>
              <SelectItem value="mg">mg</SelectItem>
              <SelectItem value="g">g</SelectItem>
              <SelectItem value="mcg">mcg</SelectItem>
              <SelectItem value="mL">mL</SelectItem>
            </SelectContent>
          </Select>
        </div>
      </div>

      <div className="space-y-2">
        <Label htmlFor="dosage">Dosage Instructions</Label>
        <Textarea
          id="dosage"
          value={dosage}
          onChange={(e) => onChange({
            ...data,
            dosageInstruction: [{
              ...data.dosageInstruction?.[0],
              text: e.target.value,
            }],
          })}
          className="bg-input-background"
        />
      </div>

      <div className="space-y-2">
        <Label htmlFor="frequency">Frequency (per day)</Label>
        <Input
          id="frequency"
          type="number"
          value={frequency}
          onChange={(e) => onChange({
            ...data,
            dosageInstruction: [{
              ...data.dosageInstruction?.[0],
              timing: {
                repeat: {
                  frequency: parseInt(e.target.value),
                  period: 1,
                  periodUnit: 'd',
                },
              },
            }],
          })}
          className="bg-input-background"
        />
      </div>
    </div>
  );
}

function ConditionForm({ data, onChange }: { data: any; onChange: (data: any) => void }) {
  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="condition">Condition</Label>
        <Input
          id="condition"
          value={data.code?.text || ''}
          onChange={(e) => onChange({
            ...data,
            code: { ...data.code, text: e.target.value },
          })}
          className="bg-input-background"
        />
      </div>
      <div className="space-y-2">
        <Label htmlFor="severity">Severity</Label>
        <Select
          value={data.severity?.coding?.[0]?.code || ''}
          onValueChange={(value) => onChange({
            ...data,
            severity: {
              coding: [{
                system: 'http://snomed.info/sct',
                code: value,
                display: value,
              }],
            },
          })}
        >
          <SelectTrigger className="bg-input-background">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="mild">Mild</SelectItem>
            <SelectItem value="moderate">Moderate</SelectItem>
            <SelectItem value="severe">Severe</SelectItem>
          </SelectContent>
        </Select>
      </div>
      <div className="space-y-2">
        <Label htmlFor="notes">Clinical Notes</Label>
        <Textarea
          id="notes"
          value={data.note?.[0]?.text || ''}
          onChange={(e) => onChange({
            ...data,
            note: [{ text: e.target.value }],
          })}
          className="bg-input-background min-h-[100px]"
        />
      </div>
    </div>
  );
}

function ObservationForm({ data, onChange }: { data: any; onChange: (data: any) => void }) {
  return (
    <div className="space-y-4">
      <div className="space-y-2">
        <Label htmlFor="observation">Observation Type</Label>
        <Input
          id="observation"
          value={data.code?.text || ''}
          onChange={(e) => onChange({
            ...data,
            code: { ...data.code, text: e.target.value },
          })}
          className="bg-input-background"
        />
      </div>
      <div className="grid grid-cols-2 gap-4">
        <div className="space-y-2">
          <Label htmlFor="value">Value</Label>
          <Input
            id="value"
            type="number"
            value={data.valueQuantity?.value || ''}
            onChange={(e) => onChange({
              ...data,
              valueQuantity: {
                ...data.valueQuantity,
                value: parseFloat(e.target.value),
              },
            })}
            className="bg-input-background"
          />
        </div>
        <div className="space-y-2">
          <Label htmlFor="observationUnit">Unit</Label>
          <Input
            id="observationUnit"
            value={data.valueQuantity?.unit || ''}
            onChange={(e) => onChange({
              ...data,
              valueQuantity: {
                ...data.valueQuantity,
                unit: e.target.value,
              },
            })}
            className="bg-input-background"
          />
        </div>
      </div>
      <div className="space-y-2">
        <Label htmlFor="interpretation">Interpretation</Label>
        <Select
          value={data.interpretation?.[0]?.coding?.[0]?.code || ''}
          onValueChange={(value) => onChange({
            ...data,
            interpretation: [{
              coding: [{
                system: 'http://terminology.hl7.org/CodeSystem/v3-ObservationInterpretation',
                code: value,
                display: value,
              }],
            }],
          })}
        >
          <SelectTrigger className="bg-input-background">
            <SelectValue />
          </SelectTrigger>
          <SelectContent>
            <SelectItem value="normal">Normal</SelectItem>
            <SelectItem value="high">High</SelectItem>
            <SelectItem value="low">Low</SelectItem>
            <SelectItem value="critical">Critical</SelectItem>
          </SelectContent>
        </Select>
      </div>
    </div>
  );
}
