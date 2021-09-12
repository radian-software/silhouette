import base64
import datetime
import os
import random
import typing

import github


class File(typing.NamedTuple):
    repo: str
    path: str
    text: str


class Github:
    def __init__(self):
        self.api = github.Github(os.environ["GITHUB_TOKEN"])
        self.username = None
        self.repo_names = None
        self.repo_default_branches = None
        self.repo_paths = {}
        self.repo_blobs = {}
        self.repo_text = {}

    def try_get_random_file(self):
        if self.username is None:
            self.username = self.api.get_user().login
        if self.repo_names is None:
            since = (datetime.datetime.now() - datetime.timedelta(days=365)).strftime(
                "%Y-%m-%d"
            )
            query = f"user:{self.username} is:public mirror:false archived:false pushed:>={since}"
            repos = self.api.search_repositories(query=query)
            self.repo_names = sorted(repo.full_name for repo in repos)
            self.repo_default_branches = {
                repo.full_name: repo.default_branch for repo in repos
            }
        repo_name = random.choice(self.repo_names)
        repo = self.api.get_repo(repo_name)
        if repo_name not in self.repo_paths:
            blobs = [
                elt
                for elt in repo.get_git_tree(
                    self.repo_default_branches[repo_name], recursive=True
                ).tree
                if elt.type == "blob" and elt.size < 1e6
            ]
            self.repo_paths[repo_name] = sorted(blob.path for blob in blobs)
            self.repo_blobs[repo_name] = {blob.path: blob.sha for blob in blobs}
        path = random.choice(self.repo_paths[repo_name])
        self.repo_text.setdefault(repo_name, {})
        if path not in self.repo_text[repo_name]:
            binary = base64.b64decode(
                repo.get_git_blob(self.repo_blobs[repo_name][path]).content
            )
            try:
                self.repo_text[repo_name][path] = binary.decode()
            except UnicodeDecodeError:
                return None
        return File(repo=repo_name, path=path, text=self.repo_text[repo_name][path])

    def get_random_file(self):
        while True:
            if f := self.try_get_random_file():
                return f
