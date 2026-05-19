# =============================================================================
# ClauseForge — Open-Source Contract Intelligence Engine
# Constructed and Owned by Vecêstá.co
# Licensed under the Apache License, Version 2.0
# =============================================================================

import datetime
import uuid

from icalendar import Calendar, Event

from clauseforge.extraction.schemas import Obligation


class ICalExporter:
    def export(self, obligations: list[Obligation], contract_name: str) -> bytes:
        cal = Calendar()
        cal.add('prodid', '-//Vecêstá.co//ClauseForge//EN')
        cal.add('version', '2.0')

        for ob in obligations:
            if not ob.deadline:
                continue

            event = Event()
            event.add('summary', f"Obligation: {contract_name}")
            event.add('description', f"{ob.description}\n\nResponsible: {ob.responsible_party}")

            dtstart = datetime.datetime.combine(ob.deadline, datetime.time.min)
            dtend = dtstart + datetime.timedelta(days=1)

            event.add('dtstart', dtstart)
            event.add('dtend', dtend)
            event.add('dtstamp', datetime.datetime.now())
            event.add('uid', f"clauseforge-{uuid.uuid4()}@vecesta.co")

            cal.add_component(event)

        return cal.to_ical()
