import { registerSupportTool } from "@/utils/supporttools";

registerSupportTool(
  "retention_admin",
  () => import("@/components/support/retention-admin.vue"),
);
