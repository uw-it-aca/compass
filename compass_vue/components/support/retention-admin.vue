<template>
  <div>
    <h1 v-if="!tool">Retention Analytics Data Admin</h1>
    <div v-if="message" class="alert" :class="messageClass" role="status">
      {{ message }}
    </div>
    <p v-if="loading">Loading…</p>
    <template v-else-if="data">
      <h2>Canvas Analytics Data</h2>
      <p>Compass jobs that fetch data from the Canvas Analytics GCS Bucket</p>
      <p>
        Runs weekly at 20:00 Sunday PST (04:00 Monday UTC), imports most recent
        week in bucket if it has not been imported already
      </p>
      <p>
        <strong>Reload:</strong> Removes the selected week's data from Compass
        and attempts to re-import from Canvas Analytics
      </p>
      <p>
        <strong>Delete:</strong> Removes the selected week's data from Compass,
        if most recent week deleted, alert status will need to be re-calculated
      </p>
      <p>
        <em>
          Both of these actions have user facing impacts, if 'good' data is
          removed and not replaced users will be missing data
        </em>
      </p>
      <table id="canvas_analytics_table" class="table text-nowrap">
        <thead>
          <tr>
            <th>Import ID</th>
            <th>Year</th>
            <th>Quarter</th>
            <th>Week</th>
            <th>Import Date</th>
            <th>Last Processed</th>
            <th>Status</th>
            <th>Students With Scores</th>
            <th>Canvas Scores Imported</th>
            <th>Signin Scores Imported</th>
            <th>Predictions Filename</th>
            <th>Reload</th>
            <th>Delete</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="item in importsPager.rows" :key="item.id">
            <td>{{ item.id }}</td>
            <td>{{ item.year }}</td>
            <td>{{ item.quarter }}</td>
            <td>{{ item.week }}</td>
            <td>{{ formatDate(item.created_date) }}</td>
            <td>{{ formatDate(item.processed_date) }}</td>
            <td>{{ item.import_status }}</td>
            <td>{{ item.student_count }}</td>
            <td>{{ item.total_scores }}</td>
            <td>{{ item.signin_scores }}</td>
            <td>{{ item.prediction_filename }}</td>
            <td>
              <button
                v-if="item.prediction_filename"
                type="button"
                class="btn btn-sm btn-outline-primary"
                :disabled="busy"
                @click="reloadImport(item.id)"
              >
                Reload
              </button>
              <span v-else>Cannot reload legacy weeks</span>
            </td>
            <td>
              <button
                type="button"
                class="btn btn-sm btn-outline-danger"
                :disabled="busy"
                @click="deleteImport(item.id)"
              >
                Delete
              </button>
            </td>
          </tr>
        </tbody>
      </table>
      <nav
        v-if="importsPager.pageCount > 1"
        aria-label="Canvas analytics data pages"
      >
        <ul class="pagination pagination-sm">
          <li
            v-for="page in importsPager.pageCount"
            :key="page"
            class="page-item"
            :class="{ active: page === importsPage }"
          >
            <button type="button" class="page-link" @click="importsPage = page">
              {{ page }}
            </button>
          </li>
        </ul>
      </nav>

      <h2>Student Alert Status</h2>
      <p>
        Calculates student alert status (colored rings) from per-course
        predictions, uses the most recently imported week
      </p>
      <p>
        This is automatically run when data is loaded/reloaded and always builds
        alerts from the most recent analytics data in Compass
      </p>
      <p>
        <strong>Current alerts generated from week: </strong>
        <template v-if="alertData.source_week">{{
          weekLabel(alertData.source_week)
        }}</template>
        <template v-else>No alerts calculated yet</template>
      </p>
      <button
        id="reload_alerts_btn"
        type="button"
        class="btn btn-sm btn-outline-primary"
        :disabled="busy"
        @click="reloadAlerts"
      >
        Calculate alerts from {{ weekLabel(alertData.current_week) }}
      </button>
      <p>
        <em>
          Manually running this should rarely be needed, only if the current
          week was deleted or a transient error prevented automatic alert
          generation
        </em>
      </p>
      <table v-if="alertData.source_week" id="prediction_table" class="table">
        <thead>
          <tr>
            <th>Students With Alert</th>
            <th>Total Success</th>
            <th>Total Warning</th>
            <th>Total Failure</th>
          </tr>
        </thead>
        <tbody>
          <tr>
            <td>{{ alertData.total_alerts }}</td>
            <td>{{ alertData.total_success }}</td>
            <td>{{ alertData.total_warning }}</td>
            <td>{{ alertData.total_danger }}</td>
          </tr>
        </tbody>
      </table>
      <p v-else>No prediction data loaded.</p>

      <h2>Canvas Analytics Files</h2>
      <p>
        List of files in Canvas Analytics GCS bucket, Compass imports data from
        these files
      </p>
      <p>
        Generated weekly by Canvas Analytics project at 06:00 Sunday PST (14:00
        Sunday UTC)
      </p>
      <p>
        <strong>Associated Import ID:</strong> The Compass Import ID (see table
        at top) for the file, "Not Imported" if data not in Compass
      </p>
      <p>
        <strong>Reload:</strong> Will attempt to load or reload the specified
        data file in Compass, useful if Compass hasn't attempted an import for
        that week
      </p>
      <template v-if="data.file_data">
        <table id="canvas_analytics_files_table" class="table text-nowrap">
          <thead>
            <tr>
              <th>File Name</th>
              <th>Associated Import ID</th>
              <th>Reload</th>
            </tr>
          </thead>
          <tbody>
            <tr v-for="file in filesPager.rows" :key="file.filename">
              <td>{{ file.filename }}</td>
              <td>{{ file.import_id }}</td>
              <td>
                <button
                  type="button"
                  class="btn btn-sm btn-outline-primary"
                  :disabled="busy"
                  @click="loadFile(file.week_string)"
                >
                  Reload
                </button>
              </td>
            </tr>
          </tbody>
        </table>
        <nav
          v-if="filesPager.pageCount > 1"
          aria-label="Canvas analytics file pages"
        >
          <ul class="pagination pagination-sm">
            <li
              v-for="page in filesPager.pageCount"
              :key="page"
              class="page-item"
              :class="{ active: page === filesPage }"
            >
              <button type="button" class="page-link" @click="filesPage = page">
                {{ page }}
              </button>
            </li>
          </ul>
        </nav>
      </template>
      <p v-else>Cannot load files list from GCS bucket.</p>

      <h2>Prediction Files</h2>
      <p>
        List of prediction files generated by Compass retention analytics jobs
      </p>
      <table
        v-if="data.prediction_files && data.prediction_files.length"
        id="prediction_files_table"
        class="table text-nowrap"
      >
        <thead>
          <tr>
            <th>File Name</th>
          </tr>
        </thead>
        <tbody>
          <tr v-for="file in data.prediction_files" :key="file.filename">
            <td>{{ file.filename }}</td>
          </tr>
        </tbody>
      </table>
      <p v-else>No prediction files found.</p>
    </template>
  </div>
</template>

<script setup>
  import { computed, onMounted, ref } from "vue";
  import { supportFetch } from "@/utils/supporttools";

  const PAGE_SIZE = 10;
  const API_BASE = "/api/internal/support/retention_admin/";

  const props = defineProps({
    pageData: { type: Object, default: () => ({}) },
    tool: { type: Object, default: null },
  });

  const data = ref(props.pageData?.imports ? props.pageData : null);
  const loading = ref(false);
  const busy = ref(false);
  const message = ref("");
  const messageIsError = ref(false);
  const importsPage = ref(1);
  const filesPage = ref(1);

  const alertData = computed(() => data.value?.alert_data || {});
  const messageClass = computed(() =>
    messageIsError.value ? "alert-danger" : "alert-success",
  );

  function paginate(rows, page) {
    return {
      rows: rows.slice((page - 1) * PAGE_SIZE, page * PAGE_SIZE),
      pageCount: Math.ceil(rows.length / PAGE_SIZE),
    };
  }

  const importsPager = computed(() =>
    paginate(data.value?.imports || [], importsPage.value),
  );
  const filesPager = computed(() =>
    paginate(
      [...(data.value?.file_data || [])].sort(
        (a, b) => b.week_key - a.week_key,
      ),
      filesPage.value,
    ),
  );

  function weekLabel(week) {
    return week ? `${week.year}-${week.quarter}-week-${week.week}` : "";
  }

  function formatDate(value) {
    return value ? new Date(value).toLocaleString() : "";
  }

  async function loadData() {
    loading.value = !data.value;
    try {
      data.value = await supportFetch(API_BASE);
    } catch (error) {
      messageIsError.value = true;
      message.value = `Unable to load retention data: ${error.message}`;
    } finally {
      loading.value = false;
    }
  }

  async function runAction(url, method) {
    busy.value = true;
    message.value = "";
    try {
      const result = await supportFetch(url, method);
      messageIsError.value = false;
      message.value = result.message || "Done";
      await loadData();
    } catch (error) {
      messageIsError.value = true;
      message.value = error.message;
    } finally {
      busy.value = false;
    }
  }

  function reloadImport(importId) {
    return runAction(`${API_BASE}manage/${importId}/`, "PUT");
  }

  function deleteImport(importId) {
    return runAction(`${API_BASE}manage/${importId}/`, "DELETE");
  }

  function reloadAlerts() {
    return runAction(`${API_BASE}reload_alerts/`, "PUT");
  }

  function loadFile(weekString) {
    return runAction(`${API_BASE}file/${weekString}/`, "PUT");
  }

  onMounted(() => {
    if (!data.value) {
      loadData();
    }
  });
</script>
