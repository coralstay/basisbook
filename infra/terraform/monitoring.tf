# ---
# title: infra/terraform/monitoring.tf
# description: '$0 무료 Google Cloud Monitoring 4대 황금 신호 대시보드, 3종 경보 정책 및 선택적 이메일·웹훅 알림 채널'
# authors: [coralstay, ai-antigravity]
# license: Apache-2.0
# status: draft
# created_date: '2026-12-28'
# updated_date: '2026-12-28'
# ---
# [왜] 추가 유료 모니터링 에이전트 없이 Google Cloud Monitoring 무료 한도 내에서
#   5xx 오류 급증, p95 지연 시간, 구조화 ERROR 로그 급증을 즉시 감지하고 런북으로 안내한다.
# [동작] 선택적 알림 채널 + 로그 기반 메트릭 + 경보 정책 3종 + 4패널 운영 대시보드 선언.
# [확인] terraform validate 및 Google Cloud Monitoring 콘솔.
# [한계] min_instance_count=0 보호를 위해 매분 유료 Uptime Check는 제외하며 GitHub Actions 합성 프로브를 병행한다.

resource "google_monitoring_notification_channel" "email" {
  count        = var.alert_email != "" ? 1 : 0
  project      = var.project_id
  display_name = "basisbook Operator Email"
  type         = "email"
  labels = {
    email_address = var.alert_email
  }
  depends_on = [google_project_service.required]
}

resource "google_monitoring_notification_channel" "webhook" {
  count        = var.alert_webhook_url != "" ? 1 : 0
  project      = var.project_id
  display_name = "basisbook Operator Webhook"
  type         = "webhook_tokenauth"
  labels = {
    url = var.alert_webhook_url
  }
  depends_on = [google_project_service.required]
}

locals {
  alert_notification_channels = concat(
    [for ch in google_monitoring_notification_channel.email : ch.name],
    [for ch in google_monitoring_notification_channel.webhook : ch.name],
  )
}

resource "google_logging_metric" "api_severe_errors" {
  project     = var.project_id
  name        = "basisbook_api_severe_errors"
  description = "Counts ERROR/CRITICAL logs emitted by basisbook-api on Cloud Run"
  filter      = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND severity>=ERROR"

  metric_descriptor {
    metric_kind = "DELTA"
    value_type  = "INT64"
  }

  depends_on = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "cloudrun_5xx_spike" {
  project      = var.project_id
  display_name = "basisbook Cloud Run 5xx Spike Alert (SEV-1)"
  combiner     = "OR"
  severity     = "CRITICAL"

  documentation {
    mime_type = "text/markdown"
    content   = "Cloud Run `basisbook-api`에서 5분 내 HTTP 5xx 오류가 5건을 초과했습니다. 즉시 `gh workflow run rollout-control.yml --ref main -f action=rollback -f tier=api`로 직전 안정 리비전(`prev-stable`)으로 복구하고 `docs/runbooks/incident-response.md` 시나리오 1을 따르세요."
  }

  conditions {
    display_name = "basisbook-api 5xx count > 5 in 5m"
    condition_threshold {
      filter          = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND metric.type=\"run.googleapis.com/request_count\" AND metric.labels.response_code_class=\"5xx\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 5
      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_SUM"
      }
    }
  }

  notification_channels = local.alert_notification_channels
  depends_on            = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "cloudrun_high_latency" {
  project      = var.project_id
  display_name = "basisbook Cloud Run High Latency p95 > 4s (SEV-2)"
  combiner     = "OR"
  severity     = "WARNING"

  documentation {
    mime_type = "text/markdown"
    content   = "Cloud Run `basisbook-api` 응답 지연 p95가 5분간 4,000ms를 초과했습니다. `docs/runbooks/incident-response.md` 시나리오 1~2를 확인하세요."
  }

  conditions {
    display_name = "basisbook-api p95 latency > 4000ms"
    condition_threshold {
      filter          = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND metric.type=\"run.googleapis.com/request_latencies\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 4000
      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_PERCENTILE_95"
      }
    }
  }

  notification_channels = local.alert_notification_channels
  depends_on            = [google_project_service.required]
}

resource "google_monitoring_alert_policy" "api_severe_errors" {
  project      = var.project_id
  display_name = "basisbook API Severe Errors >= 3 in 5m (SEV-1)"
  combiner     = "OR"
  severity     = "CRITICAL"

  documentation {
    mime_type = "text/markdown"
    content   = "`basisbook-api`에서 5분 내 ERROR 이상 구조화 로그가 3건 이상 발생했습니다. `docs/runbooks/incident-response.md`를 참조하세요."
  }

  conditions {
    display_name = "basisbook_api_severe_errors >= 3 in 5m"
    condition_threshold {
      filter          = "resource.type=\"cloud_run_revision\" AND metric.type=\"logging.googleapis.com/user/${google_logging_metric.api_severe_errors.name}\""
      duration        = "300s"
      comparison      = "COMPARISON_GT"
      threshold_value = 2
      aggregations {
        alignment_period   = "300s"
        per_series_aligner = "ALIGN_SUM"
      }
    }
  }

  notification_channels = local.alert_notification_channels
  depends_on            = [google_logging_metric.api_severe_errors]
}

resource "google_monitoring_dashboard" "basisbook_ops" {
  project = var.project_id
  dashboard_json = jsonencode({
    displayName = "basisbook Serverless Four Golden Signals"
    gridLayout = {
      columns = 2
      widgets = [
        {
          title = "Traffic & Errors (Request Count by Response Class)"
          xyChart = {
            dataSets = [{
              timeSeriesQuery = {
                timeSeriesFilter = {
                  filter = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND metric.type=\"run.googleapis.com/request_count\""
                  aggregation = {
                    alignmentPeriod    = "60s"
                    perSeriesAligner   = "ALIGN_RATE"
                    crossSeriesReducer = "REDUCE_SUM"
                    groupByFields      = ["metric.label.response_code_class"]
                  }
                }
              }
            }]
          }
        },
        {
          title = "Latency (p95 Request Latency ms)"
          xyChart = {
            dataSets = [{
              timeSeriesQuery = {
                timeSeriesFilter = {
                  filter = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND metric.type=\"run.googleapis.com/request_latencies\""
                  aggregation = {
                    alignmentPeriod  = "60s"
                    perSeriesAligner = "ALIGN_PERCENTILE_95"
                  }
                }
              }
            }]
          }
        },
        {
          title = "Saturation (Active Container Instances)"
          xyChart = {
            dataSets = [{
              timeSeriesQuery = {
                timeSeriesFilter = {
                  filter = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND metric.type=\"run.googleapis.com/container/instance_count\""
                  aggregation = {
                    alignmentPeriod    = "60s"
                    perSeriesAligner   = "ALIGN_MAX"
                    crossSeriesReducer = "REDUCE_SUM"
                  }
                }
              }
            }]
          }
        },
        {
          title = "Saturation (Memory Utilization)"
          xyChart = {
            dataSets = [{
              timeSeriesQuery = {
                timeSeriesFilter = {
                  filter = "resource.type=\"cloud_run_revision\" AND resource.labels.service_name=\"basisbook-api\" AND metric.type=\"run.googleapis.com/container/memory/utilizations\""
                  aggregation = {
                    alignmentPeriod  = "60s"
                    perSeriesAligner = "ALIGN_PERCENTILE_95"
                  }
                }
              }
            }]
          }
        }
      ]
    }
  })

  depends_on = [google_project_service.required]
}
