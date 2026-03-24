# Redis Out of Memory (OOM) Runbook

## Description
This runbook provides steps to troubleshoot and remediate a Redis Out of Memory (OOM) incident.

## Symptoms
- High memory usage alerts from Prometheus.
- Errors from API service: `OOM command not allowed when used memory > 'maxmemory'`.
- Increased latency on requests utilizing Redis cache.

## Troubleshooting Steps
1. Verify memory usage in Grafana dashboard.
2. Check `redis-cli info memory` to see current usage and `maxmemory` setting.
3. Identify big keys using `redis-cli --bigkeys`.
4. Review recent deployments for changes in caching logic.
5. Check if TTL (Time To Live) is set appropriately for cached keys.

## Remediation
1. **Short Term (Immediate):**
   - Evict volatile or old keys manually if necessary.
   - Temporarily increase `maxmemory` if physical RAM permits.
2. **Long Term:**
   - Implement appropriate TTL strategies for all keys.
   - Optimize caching serialization to reduce memory footprint.
   - Scale Redis instance or implement clustering.

## Related Components
- API Service
- Worker Service
- Redis Cache Cluster
