"""Observable interface. The fault is attached to the first read of a field."""
class Desk:
    def __init__(self, docs, cutoff, fault=None):
        self.cutoff = cutoff
        self._records = {d['id']: d for d in docs}
        self._fault = fault
        self.events = []
        self.seen = set()

    def call(self, op, arg):
        row = self._records.get(arg) if isinstance(arg, str) else None
        if op == 'list' and isinstance(arg, str):
            result = [{k:v for k,v in d.items() if k!='value'}
                      for d in self._records.values() if d['field']==arg]
            if not result:
                result = {'error':'unknown field'}
        elif op == 'read' and row:
            if self._fault == row['field']:
                self._fault = None
                result = {'error':'temporary'}
            else:
                self.seen.add(arg)
                result = row.copy()
        else:
            result = {'error':'invalid call'}
        self.events.append([op, arg, result])
        return result
