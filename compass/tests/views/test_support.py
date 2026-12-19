# Copyright 2026 UW-IT, University of Washington
# SPDX-License-Identifier: Apache-2.0

from unittest.mock import patch

from django.conf import settings

from compass.models import OMADContactQueue
from compass.models.rad_data import RADImport, RADWeek
from compass.tests import ApiTest


class SupportToolViewTest(ApiTest):
    def setUp(self):
        super().setUp()
        self.contact = OMADContactQueue.objects.create(
            json='{"contact": 1}', processing_error="bad", stack_trace="tb")
        week = RADWeek.objects.create(
            year=2024, quarter="autumn", week=3,
            key=RADWeek.build_week_key(2024, "autumn", 3))
        self.rad_import = RADImport.objects.create(
            week=week, import_status=RADImport.SUCCESS,
            prediction_filename="2024-autumn-week-3-pred.csv")

    def test_requires_support_group(self):
        for url_name in ["omad_contact_admin", "omad_contact_admin_data",
                         "retention_admin", "retention_admin_data"]:
            response = self.get_response(url_name, "jadviser")
            self.assertEqual(response.status_code, 401, url_name)

    def test_omad_contact_spa_page(self):
        self._set_user("jadviser")
        self._set_group(settings.COMPASS_SUPPORT_GROUP)
        response = self.get_response("omad_contact_admin")
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, "supporttools/spa_tool.html")
        self.assertEqual(response.context["vite_entry"],
                         "compass_vue/support/omad-contact-admin.js")
        contacts = response.context["page_data"]["contacts"]
        self.assertEqual(len(contacts), 1)
        self.assertEqual(contacts[0]["id"], self.contact.id)
        self.assertEqual(contacts[0]["processing_error"], "bad")
        self.assertEqual(contacts[0]["created"],
                         self.contact.created.isoformat())
        self.assertIsNone(contacts[0]["process_attempted_date"])
        self.assertContains(response, 'id="supporttools-spa-page-data"')

        response = self.get_response("omad_contact_admin_data")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.data["contacts"], contacts)

    @patch("compass.views.support.retention.RADStorageDao")
    def test_retention_admin_spa_page(self, mock_storage_cls):
        storage = mock_storage_cls.return_value
        storage.get_analytics_file_list.return_value = [
            "2024-autumn-week-3.csv", "2024-autumn-week-4.csv"]
        storage.get_year_quarter_week_from_filename.side_effect = [
            (2024, "autumn", 3), (2024, "autumn", 4)]
        storage.get_pred_file_list.side_effect = Exception("no bucket")

        self._set_user("jadviser")
        self._set_group(settings.COMPASS_SUPPORT_GROUP)
        response = self.get_response("retention_admin")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.context["vite_entry"],
                         "compass_vue/support/retention-admin.js")
        data = response.context["page_data"]
        self.assertEqual(data["imports"][0]["id"], self.rad_import.id)
        self.assertEqual(data["imports"][0]["import_status"], "Success")
        self.assertEqual(data["imports"][0]["week_key"],
                         self.rad_import.week.key)
        self.assertEqual(data["alert_data"]["current_week"],
                         {"year": 2024, "quarter": "autumn", "week": 3})
        self.assertIsNone(data["alert_data"]["source_week"])
        self.assertEqual(
            [f["import_id"] for f in data["file_data"]],
            [self.rad_import.id, "Not Imported"])
        self.assertEqual(data["file_data"][1]["week_string"],
                         "2024-autumn-week-4")
        self.assertIsNone(data["prediction_files"])

    @patch("compass.views.support.retention.RADStorageDao")
    def test_retention_admin_data_api(self, mock_storage_cls):
        storage = mock_storage_cls.return_value
        storage.get_analytics_file_list.side_effect = Exception("no bucket")
        storage.get_pred_file_list.return_value = ["pred.csv"]

        self._set_user("jadviser")
        self._set_group(settings.COMPASS_SUPPORT_GROUP)
        response = self.get_response("retention_admin_data")
        self.assertEqual(response.status_code, 200)
        self.assertIsNone(response.data["file_data"])
        self.assertEqual(response.data["prediction_files"],
                         [{"filename": "pred.csv"}])
        self.assertEqual(len(response.data["imports"]), 1)
