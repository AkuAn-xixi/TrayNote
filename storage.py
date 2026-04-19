import json
import os
from datetime import datetime
import uuid


class Storage:
    def __init__(self, data_file="data/notes.json"):
        self.data_file = data_file
        self._ensure_data_dir()
        self._ensure_data_file()

    def _ensure_data_dir(self):
        data_dir = os.path.dirname(self.data_file)
        if data_dir and not os.path.exists(data_dir):
            os.makedirs(data_dir)

    def _ensure_data_file(self):
        if not os.path.exists(self.data_file):
            default_data = {
                "categories": {
                    "default": {
                        "name": "默认分类",
                        "parent_id": None,
                        "content": "",
                        "created_at": datetime.now().isoformat(),
                        "updated_at": datetime.now().isoformat()
                    }
                }
            }
            self._save(default_data)

    def _load(self):
        try:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        except (FileNotFoundError, json.JSONDecodeError):
            return {"categories": {}}

    def _save(self, data):
        try:
            with open(self.data_file, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            return True
        except Exception as e:
            print(f"保存数据失败: {e}")
            return False

    def get_categories(self):
        data = self._load()
        return data.get("categories", {})

    def get_category(self, category_id):
        categories = self.get_categories()
        return categories.get(category_id)

    def add_category(self, name, parent_id=None):
        data = self._load()
        category_id = str(uuid.uuid4())[:8]
        now = datetime.now().isoformat()
        data["categories"][category_id] = {
            "name": name,
            "parent_id": parent_id,
            "content": "",
            "created_at": now,
            "updated_at": now
        }
        self._save(data)
        return category_id

    def update_category(self, category_id, name=None, content=None):
        data = self._load()
        if category_id in data["categories"]:
            if name is not None:
                data["categories"][category_id]["name"] = name
            if content is not None:
                data["categories"][category_id]["content"] = content
            data["categories"][category_id]["updated_at"] = datetime.now().isoformat()
            self._save(data)
            return True
        return False

    def delete_category(self, category_id):
        data = self._load()
        if category_id in data["categories"]:
            self._delete_category_recursive(category_id, data)
            self._save(data)
            return True
        return False
        
    def _delete_category_recursive(self, category_id, data):
        if category_id in data["categories"]:
            # 递归删除所有子分类
            sub_categories = [
                cid for cid, cat in data["categories"].items()
                if cat["parent_id"] == category_id
            ]
            for sub_cat_id in sub_categories:
                self._delete_category_recursive(sub_cat_id, data)

            # 删除该分类
            del data["categories"][category_id]
