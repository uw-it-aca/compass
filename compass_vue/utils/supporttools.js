import { createApp } from "vue";

// supporttools mounts tool components with its own bundled copy of Vue. A
// component compiled against compass's Vue loses reactivity and directives
// (e.g. v-model) under a different runtime, so supporttools is handed a
// renderless wrapper that mounts the real tool with compass's createApp.
export function wrapSupportTool(component) {
  return {
    name: "CompassSupportToolBridge",
    props: {
      pageData: { type: Object, default: () => ({}) },
      tool: { type: Object, default: null },
      links: { type: Array, default: () => [] },
    },
    render() {
      return null;
    },
    mounted() {
      this.host = document.createElement("div");
      this.$el.parentNode.insertBefore(this.host, this.$el);
      this.app = createApp(component, {
        pageData: this.pageData,
        tool: this.tool,
        links: this.links,
      });
      this.app.mount(this.host);
    },
    beforeUnmount() {
      this.app.unmount();
      this.host.remove();
    },
  };
}

export function registerSupportTool(componentKey, importComponent) {
  window.supporttoolsRegisterSpaTool(componentKey, () =>
    importComponent().then((mod) => wrapSupportTool(mod.default || mod)),
  );
}

function getCsrfToken() {
  const cookie = document.cookie
    .split(";")
    .map((c) => c.trim())
    .find((c) => c.startsWith("csrftoken="));
  return cookie
    ? decodeURIComponent(cookie.substring("csrftoken=".length))
    : null;
}

export async function supportFetch(url, method = "GET") {
  const response = await fetch(url, {
    method,
    headers: {
      "X-CSRFToken": getCsrfToken(),
      "X-Requested-With": "XMLHttpRequest",
    },
  });
  const text = await response.text();
  if (!response.ok) {
    throw new Error(text || `Request failed (${response.status})`);
  }
  return text.length ? JSON.parse(text) : {};
}
