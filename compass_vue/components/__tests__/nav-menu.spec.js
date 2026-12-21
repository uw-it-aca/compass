import { describe, it, expect, afterEach } from "vitest";
import { mount } from "@vue/test-utils";

import NavMenu from "@/components/nav-menu.vue";
import { Role } from "@/utils/roles";

function mountNav() {
  return mount(NavMenu, {
    props: { userRoles: [Role.Manager] },
    global: {
      stubs: {
        BLink: { props: ["to"], template: '<a :href="to"><slot /></a>' },
      },
    },
  });
}

describe("nav-menu compass visits gate", () => {
  afterEach(() => {
    delete window.compassVisitsEnabled;
  });

  it("hides the IC Dashboard link when compass visits is disabled", () => {
    window.compassVisitsEnabled = false;
    const wrapper = mountNav();
    expect(wrapper.find('a[href="/ic-dashboard"]').exists()).toBe(false);
  });

  it("shows the IC Dashboard link when compass visits is enabled", () => {
    window.compassVisitsEnabled = true;
    const wrapper = mountNav();
    expect(wrapper.find('a[href="/ic-dashboard"]').exists()).toBe(true);
  });
});
