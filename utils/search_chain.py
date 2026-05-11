import hashlib
import json
import os
import time

BLOCKCHAIN_FILE = "search_blockchain.json"

class SearchBlock:
    def __init__(self, index, timestamp, search_query, previous_hash, hash=None):
        self.index = index
        self.timestamp = timestamp
        self.search_query = search_query
        self.previous_hash = previous_hash
        self.hash = hash or self.calculate_hash()

    def calculate_hash(self):
        block_string = json.dumps({
            "index": self.index,
            "timestamp": self.timestamp,
            "search_query": self.search_query,
            "previous_hash": self.previous_hash
        }, sort_keys=True).encode()
        return hashlib.sha256(block_string).hexdigest()

    def to_dict(self):
        return {
            "index": self.index,
            "timestamp": self.timestamp,
            "search_query": self.search_query,
            "previous_hash": self.previous_hash,
            "hash": self.hash
        }

class SearchHistoryBlockchain:
    def __init__(self):
        self.chain = []
        self.load_chain()

    def create_genesis_block(self):
        genesis = SearchBlock(0, time.time(), "Genesis Block", "0")
        self.chain.append(genesis)
        self.save_chain()

    def get_latest_block(self):
        return self.chain[-1]

    def add_search(self, search_query):
        latest_block = self.get_latest_block()
        new_block = SearchBlock(
            index=latest_block.index + 1,
            timestamp=time.time(),
            search_query=search_query,
            previous_hash=latest_block.hash
        )
        self.chain.append(new_block)
        self.save_chain()

    def is_chain_valid(self):
        for i in range(1, len(self.chain)):
            current_block = self.chain[i]
            previous_block = self.chain[i - 1]

            if current_block.hash != current_block.calculate_hash():
                return False
            if current_block.previous_hash != previous_block.hash:
                return False
        return True

    def save_chain(self):
        with open(BLOCKCHAIN_FILE, "w") as f:
            json.dump([block.to_dict() for block in self.chain], f, indent=4)

    def load_chain(self):
        if os.path.exists(BLOCKCHAIN_FILE):
            try:
                with open(BLOCKCHAIN_FILE, "r") as f:
                    data = json.load(f)
                    if not data:  # Handle cases where the file contains an empty list []
                        self.create_genesis_block()
                        return
                    for block_data in data:
                        self.chain.append(SearchBlock(**block_data))
            except Exception:
                self.create_genesis_block()
        else:
            self.create_genesis_block()