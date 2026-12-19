# Copyright 2026 UW-IT, University of Washington
# SPDX-License-Identifier: Apache-2.0


from compass.models import OMADContactQueue
from compass.views.support import CompassSpaToolView, CompassSupportAPI


def _isoformat(value):
    return value.isoformat() if value else None


def get_omad_contact_data():
    return {
        'contacts': [{
            'id': contact.id,
            'created': _isoformat(contact.created),
            'processing_attempts': contact.processing_attempts,
            'process_attempted_date': _isoformat(
                contact.process_attempted_date),
            'processing_error': contact.processing_error,
            'json': contact.json,
            'stack_trace': contact.stack_trace,
        } for contact in OMADContactQueue.objects.all().order_by('id')]
    }


class OMADContactAdminView(CompassSpaToolView):
    def get_page_data(self):
        return get_omad_contact_data()


class OMADContactDataView(CompassSupportAPI):
    def get(self, request):
        return self.response_ok(get_omad_contact_data())
