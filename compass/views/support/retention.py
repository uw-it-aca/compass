# Copyright 2026 UW-IT, University of Washington
# SPDX-License-Identifier: Apache-2.0
from django.core.exceptions import ObjectDoesNotExist
from django.core.management import call_command
from django.db.models import Count, OuterRef, Subquery

from compass.dao.storage import RADStorageDao
from compass.models.rad_data import RADImport, RADWeek, StudentAlertStatus
from compass.views.support import CompassSpaToolView, CompassSupportAPI


def _isoformat(value):
    return value.isoformat() if value else None


def _week_data(week):
    if week is None:
        return None
    return {'year': week.year, 'quarter': week.quarter, 'week': week.week}


def get_retention_admin_data():
    imports = RADImport.objects.all().order_by('-week__key').annotate(
        total_scores=Count('week__courseanalyticsscores'),
        student_count=Subquery(
            RADImport.objects.filter(pk=OuterRef('pk'))
            .annotate(cnt=Count('week__courseanalyticsscores__uwnetid',
                                distinct=True))
            .values('cnt')[:1]
        ),
        signin_scores=Subquery(
            RADImport.objects.filter(pk=OuterRef('pk'))
            .annotate(cnt=Count('week__studentsigninanalytics'))
            .values('cnt')[:1]
        )
    ).select_related('week')
    alert_data = {
        'current_week': _week_data(RADWeek.get_most_recent_week()),
        'source_week': None,
    }
    try:
        alert_data.update({
            'source_week': _week_data(
                StudentAlertStatus.objects.all()[0].source_week),
            'total_alerts': StudentAlertStatus.objects.exclude(
                alert_status__isnull=True).count(),
            'total_success': StudentAlertStatus.objects.filter(
                alert_status=StudentAlertStatus.AlertStatus.SUCCESS)
            .count(),
            'total_warning': StudentAlertStatus.objects.filter(
                alert_status=StudentAlertStatus.AlertStatus.WARNING)
            .count(),
            'total_danger': StudentAlertStatus.objects.filter(
                alert_status=StudentAlertStatus.AlertStatus.DANGER)
            .count(),
        })
    except IndexError:
        pass

    try:
        file_data = []
        storage = RADStorageDao()
        file_list = storage.get_analytics_file_list()
        for file in file_list:
            year, quarter, week = (
                storage.get_year_quarter_week_from_filename(file))
            week_string = f"{year}-{quarter}-week-{week}"
            week_key = RADWeek.build_week_key(year, quarter, week)

            import_id = "Not Imported"
            try:
                data_import = imports.get(week__key=week_key)
                import_id = data_import.id
            except ObjectDoesNotExist:
                pass

            file_data.append({'filename': file,
                              'week_string': week_string,
                              'week_key': week_key,
                              'import_id': import_id})
    except Exception:
        file_data = None
    try:
        prediction_files = []
        storage = RADStorageDao()
        pred_file_list = storage.get_pred_file_list()
        for file in pred_file_list:
            prediction_files.append({'filename': file})
    except Exception:
        prediction_files = None

    return {
        'imports': [{
            'id': rad_import.id,
            'week_key': rad_import.week.key,
            'year': rad_import.week.year,
            'quarter': rad_import.week.quarter,
            'week': rad_import.week.week,
            'created_date': _isoformat(rad_import.created_date),
            'processed_date': _isoformat(rad_import.processed_date),
            'import_status': rad_import.get_import_status_display(),
            'student_count': rad_import.student_count,
            'total_scores': rad_import.total_scores,
            'signin_scores': rad_import.signin_scores,
            'prediction_filename': rad_import.prediction_filename,
        } for rad_import in imports],
        'alert_data': alert_data,
        'file_data': file_data,
        'prediction_files': prediction_files,
    }


class RetentionAdminView(CompassSpaToolView):
    def get_page_data(self):
        return get_retention_admin_data()


class RetentionAdminDataView(CompassSupportAPI):
    def get(self, request):
        return self.response_ok(get_retention_admin_data())


class RetentionManageView(CompassSupportAPI):
    def put(self, request, import_id):
        try:
            rad_import = RADImport.objects.get(id=import_id)
        except RADImport.DoesNotExist:
            return self.response_notfound(f'RAD Import id not'
                                          f' found: {import_id}')

        week_string = (f"{rad_import.week.year}-{rad_import.week.quarter}"
                       f"-week-{rad_import.week.week}")
        call_command("load_rad_data",
                     "--week=" + week_string,
                     "--reload")
        return self.response_ok({'message': f'Retention data reloaded for'
                                            f' import id: {import_id}'})

    def delete(self, request, import_id):
        try:
            rad_import = RADImport.objects.get(id=import_id)
        except RADImport.DoesNotExist:
            return self.response_notfound(f'RAD Import id not'
                                          f' found: {import_id}')

        rad_import.week.delete()
        return self.response_ok({'message': f'Retention data deleted for'
                                            f' import id: {import_id}'})


class RetentionReloadAlertsView(CompassSupportAPI):
    def put(self, request):
        call_command('generate_alert_status')
        return self.response_ok({'message': 'Student alert statuses reloaded'})


class RetentionLoadFromFile(CompassSupportAPI):
    def put(self, request, week_string):
        call_command("load_rad_data",
                     "--week="+week_string,
                     "--reload")
        return self.response_ok({'message': f'Retention data'
                                            f' reloaded for {week_string}'})
