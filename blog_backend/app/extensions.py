from pymongo import MongoClient

class MongoDB:
    def __init__(self):
        self.client = None
        self.db = None

    def init_app(self, url , db_name = "my_blog"):
        self.client = MongoClient(url)
        self.db = self.client[db_name]

mongo = MongoDB()

