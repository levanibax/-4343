from django.db import models
from django.contrib.auth.models import User

class Profile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    bio = models.TextField(blank=True)
    followers_count = models.PositiveIntegerField(default=0)
    posts_count = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.user.username


class Post(models.Model):
    title = models.CharField(max_length=255)
    content = models.TextField()
    author = models.ForeignKey(User, on_delete=models.CASCADE)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.title


class Follow(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name="following")
    following = models.ForeignKey(User, on_delete=models.CASCADE, related_name="followers")

    def __str__(self):
        return f"{self.user} follows {self.following}"

from django.db.models.signals import post_save, post_delete
from django.dispatch import receiver
from django.contrib.auth.models import User
from .models import Profile, Post



@receiver(post_save, sender=User)
def create_profile(sender, instance, created, **kwargs):
    if created:
        Profile.objects.create(user=instance)



@receiver(post_save, sender=Post)
def update_post_count_on_create(sender, instance, created, **kwargs):
    if created:
        profile = instance.author.profile
        profile.posts_count += 1
        profile.save()

        print(f"New post created by {instance.author.username}")


# 2. Post count update + logging (delete)
@receiver(post_delete, sender=Post)
def update_post_count_on_delete(sender, instance, **kwargs):
    profile = instance.author.profile
    if profile.posts_count > 0:
        profile.posts_count -= 1
        profile.save()

    print(f"Post deleted: {instance.title}")