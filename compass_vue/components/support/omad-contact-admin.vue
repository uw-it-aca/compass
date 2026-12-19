<template>
  <div class="omad-contact-admin">
    <h1 v-if="!tool">OMAD Contact Processing Queue</h1>
    <div v-if="error" class="alert alert-danger" role="status">{{ error }}</div>
    <p v-if="loading">Loading…</p>
    <table v-else class="table">
      <colgroup>
        <col />
        <col />
        <col />
        <col />
        <col />
        <col style="width: 60%" />
      </colgroup>
      <thead>
        <tr>
          <th>ID</th>
          <th>Created</th>
          <th>Processing attempts</th>
          <th>Last attempted</th>
          <th>Last error</th>
          <th>Contact JSON</th>
        </tr>
      </thead>
      <tbody>
        <tr v-for="contact in contacts" :key="contact.id">
          <td>{{ contact.id }}</td>
          <td>{{ formatDate(contact.created) }}</td>
          <td>{{ contact.processing_attempts }}</td>
          <td>{{ formatDate(contact.process_attempted_date) }}</td>
          <td>{{ contact.processing_error }}</td>
          <td>
            {{ contact.json }}
            <details>
              <summary>Show traceback</summary>
              <pre>{{ contact.stack_trace }}</pre>
            </details>
          </td>
        </tr>
      </tbody>
    </table>
  </div>
</template>

<script setup>
  import { onMounted, ref } from "vue";
  import { supportFetch } from "@/utils/supporttools";

  const props = defineProps({
    pageData: { type: Object, default: () => ({}) },
    tool: { type: Object, default: null },
  });

  const contacts = ref(props.pageData?.contacts || []);
  const loading = ref(false);
  const error = ref("");

  function formatDate(value) {
    return value ? new Date(value).toLocaleString() : "";
  }

  onMounted(async () => {
    if (props.pageData?.contacts) {
      return;
    }
    loading.value = true;
    try {
      contacts.value = (
        await supportFetch("/api/internal/support/omad_contact/")
      ).contacts;
    } catch (e) {
      error.value = `Unable to load contacts: ${e.message}`;
    } finally {
      loading.value = false;
    }
  });
</script>

<style scoped>
  .omad-contact-admin table {
    table-layout: fixed;
  }

  .omad-contact-admin td {
    word-break: break-word;
  }

  .omad-contact-admin tbody tr:nth-child(even) {
    background-color: #f2f2f2;
  }

  details {
    border: 1px solid #aaa;
    border-radius: 4px;
    padding: 0.5em 0.5em 0;
  }

  summary {
    font-weight: bold;
    margin: -0.5em -0.5em 0;
    padding: 0.5em;
  }

  details[open] {
    padding: 0.5em;
  }

  details[open] summary {
    border-bottom: 1px solid #aaa;
    margin-bottom: 0.5em;
  }
</style>
