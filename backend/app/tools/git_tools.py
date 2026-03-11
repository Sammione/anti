import os
import git
from .sandbox_tools import execute_in_sandbox

class GitManager:
    def __init__(self, repo_url: str, local_path: str):
        self.repo_url = repo_url
        self.local_path = local_path
        self.repo = None

    def clone_or_pull(self):
        if not os.path.exists(self.local_path):
            self.repo = git.Repo.clone_from(self.repo_url, self.local_path)
        else:
            self.repo = git.Repo(self.local_path)
            self.repo.remotes.origin.pull()
        return f"Repository ready at {self.local_path}"

    def create_branch(self, branch_name: str):
        new_branch = self.repo.create_head(branch_name)
        new_branch.checkout()
        return f"Switched to branch {branch_name}"

    def commit_and_push(self, message: str, branch_name: str):
        self.repo.git.add(A=True)
        self.repo.index.commit(message)
        origin = self.repo.remote(name='origin')
        origin.push(branch_name)
        return f"Pushed changes to {branch_name}"
