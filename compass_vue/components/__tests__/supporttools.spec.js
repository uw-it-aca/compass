import { afterEach, describe, expect, it, vi } from "vitest";
import { createApp, defineComponent, h, nextTick, ref } from "vue";
import { registerSupportTool, wrapSupportTool } from "@/utils/supporttools";

const Probe = defineComponent({
  props: { pageData: Object, tool: Object },
  setup(props) {
    const count = ref(0);
    return () =>
      h(
        "button",
        { class: "probe", onClick: () => count.value++ },
        `${props.pageData.label}:${count.value}`,
      );
  },
});

describe("supporttools bridge", () => {
  afterEach(() => {
    document.body.innerHTML = "";
    delete window.supporttoolsRegisterSpaTool;
  });

  it("registers a loader that resolves to a bridge component", async () => {
    window.supporttoolsRegisterSpaTool = vi.fn();
    registerSupportTool("probe", () => Promise.resolve({ default: Probe }));

    const [key, loader] = window.supporttoolsRegisterSpaTool.mock.calls[0];
    expect(key).toBe("probe");
    const bridge = await loader();
    expect(bridge.name).toBe("CompassSupportToolBridge");
  });

  it("mounts the tool in its own app with props and cleans up on unmount", async () => {
    const target = document.createElement("div");
    document.body.appendChild(target);

    const outer = createApp(wrapSupportTool(Probe), {
      pageData: { label: "data" },
    });
    outer.mount(target);

    const button = target.querySelector(".probe");
    expect(button.textContent).toBe("data:0");
    button.click();
    await nextTick();
    expect(button.textContent).toBe("data:1");

    outer.unmount();
    expect(target.querySelector(".probe")).toBeNull();
  });
});
