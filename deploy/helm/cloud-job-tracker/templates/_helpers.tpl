{{- define "cjt.name" -}}{{ .Release.Name }}{{- end }}

{{- define "cjt.labels" -}}
app.kubernetes.io/name: cloud-job-tracker
app.kubernetes.io/instance: {{ .Release.Name }}
app.kubernetes.io/version: {{ .Chart.AppVersion | quote }}
app.kubernetes.io/managed-by: {{ .Release.Service }}
helm.sh/chart: {{ .Chart.Name }}-{{ .Chart.Version }}
{{- end }}

{{- define "cjt.secretName" -}}
{{- if .Values.secrets.existingSecret }}{{ .Values.secrets.existingSecret }}{{ else }}{{ include "cjt.name" . }}-secrets{{ end }}
{{- end }}

{{/* Environment shared by the API pods and the migration job. DATABASE_URL is assembled from the
     secret password with Kubernetes $(VAR) expansion, so the password never appears in the manifest. */}}
{{- define "cjt.appEnv" -}}
- name: ENVIRONMENT
  value: {{ .Values.api.environment | quote }}
- name: CORS_ORIGINS
  value: {{ .Values.api.corsOrigins | quote }}
- name: JWT_SECRET
  valueFrom:
    secretKeyRef: { name: {{ include "cjt.secretName" . }}, key: jwt-secret }
- name: POSTGRES_PASSWORD
  valueFrom:
    secretKeyRef: { name: {{ include "cjt.secretName" . }}, key: postgres-password }
- name: DATABASE_URL
  value: "postgresql+psycopg://{{ .Values.postgres.user }}:$(POSTGRES_PASSWORD)@{{ include "cjt.name" . }}-postgres:5432/{{ .Values.postgres.database }}"
{{- end }}

{{- define "cjt.podSecurity" -}}
runAsNonRoot: true
runAsUser: 10001
seccompProfile: { type: RuntimeDefault }
{{- end }}

{{- define "cjt.containerSecurity" -}}
allowPrivilegeEscalation: false
readOnlyRootFilesystem: true
capabilities: { drop: ["ALL"] }
{{- end }}
