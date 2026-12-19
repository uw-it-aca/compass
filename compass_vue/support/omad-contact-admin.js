import { registerSupportTool } from "@/utils/supporttools";

registerSupportTool(
  "omad_contact_admin",
  () => import("@/components/support/omad-contact-admin.vue"),
);
