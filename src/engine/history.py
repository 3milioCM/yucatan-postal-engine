from src.core.stack import Stack
from src.core.queue import Queue


class QueryHistoryManager:
    def __init__(self):
        self.pending_queue = Queue()
        self.undo_stack = Stack()
        self.redo_stack = Stack()

    def enqueue_query(self, query_spec):
        self.pending_queue.enqueue(query_spec)

    def has_pending(self):
        return not self.pending_queue.is_empty()

    def next_pending(self):
        return self.pending_queue.dequeue()

    def record_executed(self, query_spec):
        self.undo_stack.push(query_spec)
        # Al ejecutar una nueva consulta, se limpia el historial de redo
        while not self.redo_stack.is_empty():
            self.redo_stack.pop()

    def undo(self):
        if self.undo_stack.is_empty():
            return None
        item = self.undo_stack.pop()
        self.redo_stack.push(item)
        return item

    def redo(self):
        if self.redo_stack.is_empty():
            return None
        item = self.redo_stack.pop()
        self.undo_stack.push(item)
        return item