import { afterEach, describe, expect, it, vi } from "vitest";
import { flushPromises, mount } from "@vue/test-utils";
import RetentionAdmin from "@/components/support/retention-admin.vue";

const pageData = {
  imports: Array.from({ length: 12 }, (_, i) => ({
    id: 100 - i,
    week_key: 2024403 - i,
    year: 2024,
    quarter: "autumn",
    week: 3,
    created_date: null,
    processed_date: null,
    import_status: "Success",
    student_count: 1,
    total_scores: 2,
    signin_scores: 3,
    prediction_filename: i === 1 ? null : "pred.csv",
  })),
  alert_data: {
    current_week: { year: 2024, quarter: "autumn", week: 3 },
    source_week: null,
  },
  file_data: null,
  prediction_files: [],
};

function jsonResponse(body) {
  return Promise.resolve({
    ok: true,
    text: () => Promise.resolve(JSON.stringify(body)),
  });
}

describe("Retention admin support tool", () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it("renders server page data without fetching", async () => {
    const fetchMock = vi.fn();
    vi.stubGlobal("fetch", fetchMock);
    const wrapper = mount(RetentionAdmin, { props: { pageData } });
    await flushPromises();

    expect(fetchMock).not.toHaveBeenCalled();
    expect(wrapper.find("h1").exists()).toBe(true);
    const rows = wrapper.findAll("#canvas_analytics_table tbody tr");
    expect(rows).toHaveLength(10);
    expect(rows[1].text()).toContain("Cannot reload legacy weeks");
    expect(wrapper.text()).toContain(
      "Calculate alerts from 2024-autumn-week-3",
    );
    expect(wrapper.text()).toContain("Cannot load files list from GCS bucket.");

    await wrapper.findAll(".page-link")[1].trigger("click");
    expect(wrapper.findAll("#canvas_analytics_table tbody tr")).toHaveLength(2);
  });

  it("fetches data when mounted from SPA navigation", async () => {
    const fetchMock = vi.fn(() => jsonResponse(pageData));
    vi.stubGlobal("fetch", fetchMock);
    const wrapper = mount(RetentionAdmin, { props: { tool: { mode: "spa" } } });
    await flushPromises();

    expect(fetchMock).toHaveBeenCalledWith(
      "/api/internal/support/retention_admin/",
      expect.objectContaining({ method: "GET" }),
    );
    expect(wrapper.find("h1").exists()).toBe(false);
    expect(wrapper.findAll("#canvas_analytics_table tbody tr")).toHaveLength(
      10,
    );
  });

  it("runs an action then reloads the data", async () => {
    const fetchMock = vi.fn((url, options) =>
      options.method === "DELETE"
        ? jsonResponse({ message: "deleted" })
        : jsonResponse(pageData),
    );
    vi.stubGlobal("fetch", fetchMock);
    const wrapper = mount(RetentionAdmin, { props: { pageData } });

    await wrapper.find(".btn-outline-danger").trigger("click");
    await flushPromises();

    expect(fetchMock).toHaveBeenNthCalledWith(
      1,
      "/api/internal/support/retention_admin/manage/100/",
      expect.objectContaining({ method: "DELETE" }),
    );
    expect(fetchMock).toHaveBeenNthCalledWith(
      2,
      "/api/internal/support/retention_admin/",
      expect.objectContaining({ method: "GET" }),
    );
    expect(wrapper.find(".alert-success").text()).toBe("deleted");
  });
});
