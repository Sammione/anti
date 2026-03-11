from github import Github
from ..config import settings

class GitHubManager:
    def __init__(self):
        self.gh = Github(settings.GITHUB_TOKEN)
        self.repo = self.gh.get_repo(settings.GITHUB_REPOSITORY)

    def create_pull_request(self, title: str, body: str, head: str, base: str = "main"):
        pr = self.repo.create_pull(title=title, body=body, head=head, base=base)
        return pr.html_url
