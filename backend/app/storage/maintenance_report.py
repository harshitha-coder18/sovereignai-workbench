from app.storage.database_maintenance import database_maintenance_service


def run_maintenance_report():
    integrity = database_maintenance_service.check_integrity()
    statistics = database_maintenance_service.get_statistics()

    return {
        "integrity": integrity,
        "statistics": statistics,
        "overall_status": "healthy" if integrity["healthy"] else "warning",
    }
