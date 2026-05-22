<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import {
  Activity,
  AlertTriangle,
  CheckCircle2,
  ClipboardCheck,
  ClipboardList,
  Copy,
  FileText,
  Gauge,
  History,
  LoaderCircle,
  Printer,
  RotateCcw,
  Wrench,
  Zap
} from '@lucide/vue'

const API_URL = import.meta.env.VITE_API_URL || 'http://localhost:8025'

const initialForm = {
  machine_name: 'ЭМ-400-2',
  machine_type: 'Асинхронная электронная машина',
  operator: 'Инженер смены',
  operating_hours: 18500,
  voltage: 398,
  current: 82,
  power_kw: 28,
  temperature_c: 64,
  vibration_mm_s: 3.8,
  insulation_mohm: 18,
  bearing_temp_c: 58,
  noise_db: 74,
  speed_rpm: 1480,
  load_percent: 78,
  notes: ''
}

const form = reactive({ ...initialForm })
const report = ref(null)
const history = ref([])
const loading = ref(false)
const historyLoading = ref(false)
const loadingReportId = ref(null)
const errorMessage = ref('')
const copied = ref(false)
const currentStageIndex = ref(0)
let diagnosticTimer = null

const diagnosticStages = [
  'Проверка входных данных',
  'Сравнение с нормальными диапазонами',
  'Расчет индекса технического состояния',
  'Формирование причин и рекомендаций',
  'Сохранение отчета в базе'
]

const parameterGroups = [
  {
    title: 'Паспортные данные',
    fields: [
      { key: 'machine_name', label: 'Обозначение машины', type: 'text' },
      { key: 'machine_type', label: 'Тип машины', type: 'text' },
      { key: 'operator', label: 'Ответственный', type: 'text' },
      { key: 'operating_hours', label: 'Наработка', unit: 'ч', type: 'number', min: 0, step: 100 }
    ]
  },
  {
    title: 'Электрические параметры',
    fields: [
      { key: 'voltage', label: 'Напряжение', unit: 'В', type: 'number', min: 1, step: 1 },
      { key: 'current', label: 'Ток', unit: 'А', type: 'number', min: 0.1, step: 0.1 },
      { key: 'power_kw', label: 'Мощность', unit: 'кВт', type: 'number', min: 0.1, step: 0.1 },
      { key: 'insulation_mohm', label: 'Сопротивление изоляции', unit: 'МОм', type: 'number', min: 0, step: 0.1 }
    ]
  },
  {
    title: 'Механические и тепловые параметры',
    fields: [
      { key: 'temperature_c', label: 'Температура корпуса', unit: '°C', type: 'number', step: 0.1 },
      { key: 'bearing_temp_c', label: 'Температура подшипников', unit: '°C', type: 'number', step: 0.1 },
      { key: 'vibration_mm_s', label: 'Вибрация', unit: 'мм/с', type: 'number', min: 0, step: 0.1 },
      { key: 'noise_db', label: 'Шум', unit: 'дБ', type: 'number', min: 0, step: 0.1 },
      { key: 'speed_rpm', label: 'Частота вращения', unit: 'об/мин', type: 'number', min: 1, step: 1 },
      { key: 'load_percent', label: 'Загрузка', unit: '%', type: 'number', min: 0, step: 0.1 }
    ]
  }
]

const statusClass = computed(() => {
  if (!report.value) return 'idle'
  if (report.value.result.score >= 85) return 'good'
  if (report.value.result.score >= 70) return 'warning'
  return 'critical'
})

const activeStage = computed(() => diagnosticStages[Math.min(currentStageIndex.value, diagnosticStages.length - 1)])

const loadingProgress = computed(() => {
  const progress = ((currentStageIndex.value + 1) / diagnosticStages.length) * 100
  return `${Math.min(100, Math.round(progress))}%`
})

const reportText = computed(() => {
  if (!report.value) return ''
  const result = report.value.result
  const input = report.value.input_data
  const summary = (result.summary || [])
    .map((item) => `- ${item.label}: ${item.value} ${item.unit || ''}. ${item.interpretation}`.trim())
    .join('\n')
  const rows = result.assessments
    .map((item) => {
      const causes = item.possible_causes?.length ? `\n  Возможные причины: ${item.possible_causes.join('; ')}` : ''
      const actions = item.control_actions?.length ? `\n  Контрольные действия: ${item.control_actions.join('; ')}` : ''
      return [
        `- ${item.label}: ${item.value} ${item.unit} - ${statusLabel(item.status)}.`,
        `  Норма: ${item.normal_range || 'не задана'}. Отклонение: ${item.deviation || 'нет'}.`,
        `  ${item.message}`,
        causes,
        actions
      ].join('\n')
    })
    .join('\n')
  const details = (result.diagnostic_details || [])
    .map((item) => `- ${item.title}: ${item.description}`)
    .join('\n')
  const recs = result.recommendations.map((item) => `- ${priorityLabel(item.priority)}: ${item.text}`).join('\n')
  const maintenance = (result.maintenance_plan || []).map((item) => `- ${item}`).join('\n')
  const monitoring = (result.monitoring_plan || []).map((item) => `- ${item}`).join('\n')

  return [
    `Отчет #${report.value.id}`,
    `Машина: ${report.value.machine_name}`,
    `Тип: ${report.value.machine_type}`,
    `Ответственный: ${report.value.operator}`,
    `Дата: ${formatDate(report.value.created_at)}`,
    '',
    `Итоговая оценка: ${result.score}/100`,
    `Состояние: ${result.status}`,
    `Риск: ${result.risk_level}`,
    `Заключение: ${result.conclusion}`,
    '',
    'Сводка диагностики:',
    summary || '- Сводка отсутствует.',
    '',
    'Методика:',
    result.methodology || 'Диагностика выполнена по рабочим параметрам машины.',
    '',
    'Детальная диагностика:',
    details || '- Дополнительные диагностические выводы отсутствуют.',
    '',
    'Рабочие параметры:',
    rows,
    '',
    'План обслуживания:',
    maintenance || '- План обслуживания не сформирован.',
    '',
    'План контроля:',
    monitoring || '- План контроля не сформирован.',
    '',
    'Рекомендации:',
    recs || '- Рекомендации не требуются.',
    input.notes ? `\nПримечание: ${input.notes}` : ''
  ].join('\n')
})

onMounted(() => {
  fetchHistory()
})

async function submitDiagnostics() {
  startDiagnosticLoading()
  errorMessage.value = ''
  copied.value = false
  try {
    const response = await fetch(`${API_URL}/api/diagnostics`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(normalizedForm())
    })

    if (!response.ok) {
      const details = await response.json().catch(() => null)
      throw new Error(details?.detail ? formatApiError(details.detail) : 'Не удалось выполнить диагностику')
    }

    currentStageIndex.value = diagnosticStages.length - 1
    report.value = await response.json()
    await fetchHistory()
  } catch (error) {
    errorMessage.value = error.message || 'Ошибка соединения с сервером'
  } finally {
    stopDiagnosticLoading()
  }
}

async function fetchHistory() {
  historyLoading.value = true
  try {
    const response = await fetch(`${API_URL}/api/reports`)
    if (response.ok) {
      history.value = await response.json()
    }
  } finally {
    historyLoading.value = false
  }
}

async function loadReport(id) {
  errorMessage.value = ''
  loadingReportId.value = id
  try {
    const response = await fetch(`${API_URL}/api/reports/${id}`)
    if (!response.ok) {
      errorMessage.value = 'Не удалось открыть отчет'
      return
    }
    report.value = await response.json()
  } finally {
    loadingReportId.value = null
  }
}

async function copyReport() {
  if (!reportText.value) return
  await navigator.clipboard.writeText(reportText.value)
  copied.value = true
  window.setTimeout(() => {
    copied.value = false
  }, 1800)
}

function printReport() {
  window.print()
}

function resetForm() {
  Object.assign(form, initialForm)
  report.value = null
  errorMessage.value = ''
}

function startDiagnosticLoading() {
  loading.value = true
  currentStageIndex.value = 0
  window.clearInterval(diagnosticTimer)
  diagnosticTimer = window.setInterval(() => {
    if (currentStageIndex.value < diagnosticStages.length - 1) {
      currentStageIndex.value += 1
    }
  }, 520)
}

function stopDiagnosticLoading() {
  window.clearInterval(diagnosticTimer)
  window.setTimeout(() => {
    loading.value = false
  }, 220)
}

function normalizedForm() {
  return Object.fromEntries(
    Object.entries(form).map(([key, value]) => {
      if (key === 'notes' || key === 'machine_name' || key === 'machine_type' || key === 'operator') {
        return [key, value]
      }
      return [key, Number(value)]
    })
  )
}

function statusLabel(status) {
  return {
    normal: 'норма',
    warning: 'предупреждение',
    critical: 'критично'
  }[status]
}

function priorityLabel(priority) {
  return {
    high: 'Высокий приоритет',
    medium: 'Средний приоритет',
    low: 'Низкий приоритет'
  }[priority]
}

function detailIcon(severity) {
  return severity === 'critical' ? AlertTriangle : severity === 'warning' ? Wrench : CheckCircle2
}

function formatDate(value) {
  return new Intl.DateTimeFormat('ru-RU', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  }).format(new Date(value))
}

function formatApiError(detail) {
  if (!Array.isArray(detail)) return String(detail)
  return detail.map((item) => `${item.loc?.at(-1) || 'поле'}: ${item.msg}`).join('; ')
}
</script>

<template>
  <main class="app-shell">
    <header class="topbar">
      <div class="brand">
        <div class="brand-mark">
          <Zap :size="22" />
        </div>
        <div>
          <span>EMDiag</span>
          <strong>Диагностика электронной машины</strong>
        </div>
      </div>
    </header>

    <section class="workspace">
      <form class="diagnostic-form" @submit.prevent="submitDiagnostics">
        <div class="section-heading">
          <div>
            <p>Рабочие параметры</p>
            <h1>Техническое состояние по измерениям</h1>
          </div>
          <Activity :size="28" />
        </div>

        <div v-for="group in parameterGroups" :key="group.title" class="form-group">
          <h2>{{ group.title }}</h2>
          <div class="field-grid">
            <label v-for="field in group.fields" :key="field.key" class="field">
              <span>{{ field.label }}</span>
              <div class="input-wrap">
                <input
                  v-model="form[field.key]"
                  :type="field.type"
                  :min="field.min"
                  :step="field.step"
                  required
                />
                <small v-if="field.unit">{{ field.unit }}</small>
              </div>
            </label>
          </div>
        </div>

        <label class="field notes">
          <span>Примечание</span>
          <textarea v-model="form.notes" rows="3" placeholder="Краткое описание условий работы"></textarea>
        </label>

        <p v-if="errorMessage" class="error-message">{{ errorMessage }}</p>

        <div class="form-actions">
          <button class="primary-btn" type="submit" :disabled="loading">
            <LoaderCircle v-if="loading" class="spin" :size="18" />
            <ClipboardCheck v-else :size="18" />
            <span>{{ loading ? activeStage : 'Выполнить диагностику' }}</span>
          </button>
          <button class="ghost-btn" type="button" @click="resetForm">
            <RotateCcw :size="18" />
            <span>Сбросить</span>
          </button>
        </div>
      </form>

      <aside class="result-panel">
        <div v-if="loading" class="diagnostic-loading no-print">
          <div class="loading-head">
            <LoaderCircle class="spin" :size="34" />
            <div>
              <span>Загрузка диагностики</span>
              <h2>{{ activeStage }}</h2>
            </div>
          </div>
          <div class="loading-bar">
            <i :style="{ width: loadingProgress }"></i>
          </div>
          <ol class="loading-steps">
            <li
              v-for="(stage, index) in diagnosticStages"
              :key="stage"
              :class="{ active: index === currentStageIndex, done: index < currentStageIndex }"
            >
              <CheckCircle2 v-if="index < currentStageIndex" :size="17" />
              <LoaderCircle v-else-if="index === currentStageIndex" class="spin" :size="17" />
              <span v-else></span>
              {{ stage }}
            </li>
          </ol>
        </div>

        <div v-else-if="report" class="report print-area">
          <div class="report-top">
            <div>
              <span class="report-id">Отчет #{{ report.id }}</span>
              <h2>{{ report.result.status }}</h2>
              <p>{{ report.result.conclusion }}</p>
            </div>
            <div :class="['score-ring', statusClass]">
              <strong>{{ report.result.score }}</strong>
              <span>/100</span>
            </div>
          </div>

          <div class="report-meta">
            <div>
              <span>Машина</span>
              <strong>{{ report.machine_name }}</strong>
            </div>
            <div>
              <span>Тип</span>
              <strong>{{ report.machine_type }}</strong>
            </div>
            <div>
              <span>Дата</span>
              <strong>{{ formatDate(report.created_at) }}</strong>
            </div>
            <div>
              <span>Риск</span>
              <strong>{{ report.result.risk_level }}</strong>
            </div>
          </div>

          <div v-if="report.result.summary?.length" class="summary-grid">
            <article v-for="item in report.result.summary" :key="item.label" class="summary-item">
              <span>{{ item.label }}</span>
              <strong>{{ item.value }} {{ item.unit }}</strong>
              <p>{{ item.interpretation }}</p>
            </article>
          </div>

          <div class="toolbar no-print">
            <button class="icon-btn" type="button" title="Скопировать отчет" @click="copyReport">
              <Copy :size="18" />
              <span>{{ copied ? 'Скопировано' : 'Копировать' }}</span>
            </button>
            <button class="icon-btn" type="button" title="Печать отчета" @click="printReport">
              <Printer :size="18" />
              <span>Печать</span>
            </button>
          </div>

          <section v-if="report.result.diagnostic_details?.length" class="diagnostic-details">
            <h3><ClipboardList :size="18" /> Детальная диагностика</h3>
            <article
              v-for="item in report.result.diagnostic_details"
              :key="item.title"
              :class="['detail-item', item.severity]"
            >
              <component :is="detailIcon(item.severity)" :size="18" />
              <div>
                <strong>{{ item.title }}</strong>
                <p>{{ item.description }}</p>
              </div>
            </article>
          </section>

          <section v-if="report.result.critical_factors?.length" class="critical-factors">
            <h3><AlertTriangle :size="18" /> Критические факторы</h3>
            <ul>
              <li v-for="item in report.result.critical_factors" :key="item">{{ item }}</li>
            </ul>
          </section>

          <div class="assessment-list">
            <article
              v-for="item in report.result.assessments"
              :key="item.key"
              :class="['assessment', item.status]"
            >
              <div class="assessment-value">
                <span>{{ item.label }}</span>
                <strong>{{ item.value }} {{ item.unit }}</strong>
                <small>{{ statusLabel(item.status) }}</small>
              </div>
              <div class="assessment-body">
                <p>{{ item.message }}</p>
                <dl>
                  <div>
                    <dt>Норма</dt>
                    <dd>{{ item.normal_range || 'не задана' }}</dd>
                  </div>
                  <div>
                    <dt>Допуск</dt>
                    <dd>{{ item.warning_range || 'не задан' }}</dd>
                  </div>
                  <div>
                    <dt>Отклонение</dt>
                    <dd>{{ item.deviation || 'нет' }}</dd>
                  </div>
                  <div>
                    <dt>Вклад в риск</dt>
                    <dd>{{ item.severity_points || item.contribution }} балл.</dd>
                  </div>
                </dl>
                <div v-if="item.possible_causes?.length" class="mini-list">
                  <span>Возможные причины</span>
                  <ul>
                    <li v-for="cause in item.possible_causes" :key="cause">{{ cause }}</li>
                  </ul>
                </div>
                <div v-if="item.control_actions?.length" class="mini-list">
                  <span>Контрольные действия</span>
                  <ul>
                    <li v-for="action in item.control_actions" :key="action">{{ action }}</li>
                  </ul>
                </div>
              </div>
            </article>
          </div>

          <section class="plans">
            <div>
              <h3><Wrench :size="18" /> План обслуживания</h3>
              <ul>
                <li v-for="item in report.result.maintenance_plan" :key="item">{{ item }}</li>
              </ul>
            </div>
            <div>
              <h3><Gauge :size="18" /> План контроля</h3>
              <ul>
                <li v-for="item in report.result.monitoring_plan" :key="item">{{ item }}</li>
              </ul>
            </div>
          </section>

          <section class="methodology">
            <h3>Методика оценки</h3>
            <p>{{ report.result.methodology }}</p>
          </section>

          <div class="recommendations">
            <h3>Рекомендации</h3>
            <ul>
              <li v-for="item in report.result.recommendations" :key="item.text" :class="item.priority">
                <span>{{ priorityLabel(item.priority) }}</span>
                <p>{{ item.text }}</p>
              </li>
            </ul>
          </div>
        </div>

        <div v-else class="empty-report">
          <Gauge :size="44" />
          <h2>Отчет появится после диагностики</h2>
          <p>Заполните параметры машины и запустите расчет.</p>
        </div>

        <div class="history no-print">
          <div class="history-title">
            <History :size="18" />
            <h2>Последние отчеты</h2>
          </div>
          <div v-if="historyLoading" class="history-muted">Загрузка...</div>
          <button
            v-for="item in history"
            :key="item.id"
            type="button"
            class="history-item"
            :disabled="loadingReportId === item.id"
            @click="loadReport(item.id)"
          >
            <LoaderCircle v-if="loadingReportId === item.id" class="spin" :size="17" />
            <FileText v-else :size="17" />
            <span>
              <strong>{{ item.machine_name }}</strong>
              <small>{{ item.status }} · {{ formatDate(item.created_at) }}</small>
            </span>
            <b>{{ item.score }}</b>
          </button>
          <div v-if="!historyLoading && history.length === 0" class="history-muted">История пока пустая</div>
        </div>
      </aside>
    </section>
  </main>
</template>
