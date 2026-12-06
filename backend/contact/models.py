from django.db import models

TOPICS = [
    "General question",
    "Billing and subscriptions",
    "Parent accounts",
    "Report a problem with a question",
    "Schools and partnerships",
]


class ContactMessage(models.Model):
    """A message from the Contact page. Read and mark handled in the admin."""

    name = models.CharField(max_length=120)
    email = models.EmailField()
    topic = models.CharField(max_length=60, choices=[(t, t) for t in TOPICS], default=TOPICS[0])
    message = models.TextField(max_length=5000)
    handled = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True, db_index=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.topic} from {self.email}"
