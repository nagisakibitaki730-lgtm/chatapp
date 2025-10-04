from django.contrib.auth.models import AbstractUser
from django.db import models
#データベースを設計

class User(AbstractUser): #抽象的なユーザー→ある程度の情報は入っている
    icon = models.ImageField(null=True, blank=True)
                             #データーベースとして　　#フォームの送信として

class Talk(models.Model):
    message = models.CharField(max_length=500)
    sender = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="sent_talk"#逆参照　UserからTalkが取れる
    )
    receiver = models.ForeignKey(
        User, on_delete=models.CASCADE, related_name="received_talk"
    )
    time = models.DateTimeField(auto_now_add=True)


    def __str__(self):
        return "{} -> {}".format(self.sender, self.receiver)
