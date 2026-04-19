from storage import Storage


class NoteManager:
    def __init__(self):
        self.storage = Storage()

    def get_category_tree(self):
        categories = self.storage.get_categories()
        tree = []
        # 先找根分类
        for cat_id, cat in categories.items():
            if cat["parent_id"] is None:
                tree.append(self._build_node(cat_id, cat, categories))
        return tree

    def _build_node(self, cat_id, cat, all_categories):
        node = {
            "id": cat_id,
            "name": cat["name"],
            "content": cat.get("content", ""),
            "children": []
        }
        for child_id, child in all_categories.items():
            if child["parent_id"] == cat_id:
                node["children"].append(self._build_node(child_id, child, all_categories))
        return node

    def get_flat_categories(self):
        categories = self.storage.get_categories()
        return [
            {
                "id": cat_id,
                "name": cat["name"],
                "content": cat.get("content", "")
            }
            for cat_id, cat in categories.items()
        ]

    def create_category(self, name, parent_id=None):
        return self.storage.add_category(name, parent_id)

    def update_category(self, category_id, name=None, content=None):
        return self.storage.update_category(category_id, name, content)

    def delete_category(self, category_id):
        return self.storage.delete_category(category_id)

    def get_category(self, category_id):
        return self.storage.get_category(category_id)

    def get_all_categories(self):
        return self.storage.get_categories()
