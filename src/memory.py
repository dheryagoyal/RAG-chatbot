import sqlite3

from langgraph.checkpoint.sqlite import SqliteSaver

from src.config import CHECKPOINT_DB_PATH


class MemoryManager:

    def __init__(self, db_path=CHECKPOINT_DB_PATH):

        db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.connection = sqlite3.connect(
            str(db_path),
            check_same_thread=False
        )

        self.checkpointer = SqliteSaver(
            self.connection
        )

        self.checkpointer.setup()

    def get_checkpointer(self):

        return self.checkpointer

    def get_config(self, thread_id):

        return {
            "configurable": {
                "thread_id": thread_id
            }
        }

    def close(self):

        self.connection.close()