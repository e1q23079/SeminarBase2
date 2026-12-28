import uuid
from django.db import models
from django.contrib.auth.models import User
import os
from django.core.exceptions import ValidationError


# セミナーモデル
class Seminar(models.Model):

    uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="UUID"
    )

    title = models.CharField(max_length=200, verbose_name="セミナー名")
    description = models.TextField(verbose_name="詳細")

    content = models.TextField(verbose_name="コンテンツ", blank=True)

    public = models.BooleanField(default=False, verbose_name="公開")

    manage = models.BooleanField(default=False, verbose_name="管理モード")

    join_flag = models.BooleanField(default=False, verbose_name="参加受付")

    participation_benefits = models.URLField(
        verbose_name="参加特典URL",
        blank=True,
        null=True
    )

    class Meta:
        verbose_name = "セミナー"
        verbose_name_plural = "「セミナー」 一覧"

        ordering = ['-id']

    def __str__(self):
        return self.title


# 受講者モデル
class Members(models.Model):

    uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="UUID"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="ユーザー"
    )

    seminar = models.ForeignKey(
        Seminar,
        on_delete=models.CASCADE,
        verbose_name="セミナー",
        related_name="members"
    )

    progress = models.IntegerField(default=0, verbose_name="進捗")

    last_access = models.DateTimeField(
        default=None,
        null=True,
        blank=True,
        verbose_name="最終アクセス日時"
    )

    request = models.BooleanField(default=False, verbose_name="リクエスト")

    last_request = models.DateTimeField(
        default=None,
        null=True,
        blank=True,
        verbose_name="最終リクエスト日時"
    )

    join = models.BooleanField(default=False, verbose_name="参加受付")

    last_join = models.DateTimeField(
        default=None,
        null=True,
        blank=True,
        verbose_name="参加受付日時"
    )

    join_uuid = models.UUIDField(
        default=None,
        null=True,
        blank=True,
        unique=True,
        verbose_name="参加受付コード"
    )

    join_issued_at = models.DateTimeField(
        default=None,
        null=True,
        blank=True,
        verbose_name="参加受付コード発行日時"
    )

    # フルネームを表示するためのメソッド
    def full_name(self):
        return f"{self.user.last_name} {self.user.first_name}"
    full_name.short_description = "名前"

    class Meta:
        verbose_name = "受講者"
        verbose_name_plural = "「受講者」 一覧"

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'seminar'],
                name='unique_member_per_seminar'
            )
        ]

        ordering = ['user__username']

    # スーパーユーザーを除外
    def clean(self):
        if self.user.is_superuser:
            raise ValidationError(
                "スーパーユーザーは受講者として追加することはできません。"  # noqa: E501
            )
        super().clean()

    def __str__(self):
        return self.user.username


# マネージャーモデル
class Manager(models.Model):

    uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="UUID"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="ユーザー"
    )

    seminar = models.ForeignKey(
        Seminar,
        on_delete=models.CASCADE,
        verbose_name="セミナー",
        related_name="managers"
    )

    # フルネームを表示するためのメソッド
    def full_name(self):
        return f"{self.user.last_name} {self.user.first_name}"
    full_name.short_description = "名前"

    class Meta:
        verbose_name = "マネージャー"
        verbose_name_plural = "「マネージャー」 一覧"

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'seminar'],
                name='unique_manager_per_seminar'
            )
        ]

        ordering = ['user__username']

    def clean(self):
        # セミナーが管理モードでない場合は保存できないようにする
        if not self.seminar_id:  # type: ignore
            raise ValidationError("セミナーを指定してください。")
        # セミナーが管理モードでない場合は保存できないようにする
        # if not self.seminar.manage:
        #     raise ValidationError("このセミナーは管理モードではありません。")

        # スーパーユーザーを除外
        if self.user.is_superuser:
            raise ValidationError(
                "スーパーユーザーはマネージャーとして追加することはできません。"  # noqa: E501
            )
        super().clean()

    def __str__(self):
        return self.user.username


# ゲストモデル
class Guest(models.Model):

    uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="UUID"
    )

    user = models.ForeignKey(
        User,
        on_delete=models.CASCADE,
        verbose_name="ユーザー"
    )

    seminar = models.ForeignKey(
        Seminar,
        on_delete=models.CASCADE,
        verbose_name="セミナー",
        related_name="guests"
    )

    # フルネームを表示するためのメソッド
    def full_name(self):
        return f"{self.user.last_name} {self.user.first_name}"
    full_name.short_description = "名前"

    class Meta:
        verbose_name = "ゲスト"
        verbose_name_plural = "「ゲスト」 一覧"

        constraints = [
            models.UniqueConstraint(
                fields=['user', 'seminar'],
                name='unique_guest_per_seminar'
            )
        ]

        ordering = ['user__username']

    def clean(self):
        # セミナーが管理モードでない場合は保存できないようにする
        if not self.seminar_id:  # type: ignore
            raise ValidationError("セミナーを指定してください。")
        # セミナーが管理モードでない場合は保存できないようにする
        # if not self.seminar.manage:
        #     raise ValidationError("このセミナーは管理モードではありません。")

        # スーパーユーザーを除外
        if self.user.is_superuser:
            raise ValidationError(
                "スーパーユーザーはゲストとして追加することはできません。"  # noqa: E501
            )
        super().clean()

    def __str__(self):
        return self.user.username


def get_seminar_file_path(instance, filename):
    """
    セミナーファイルの保存パスを生成する関数
    Args:
        instance (_type_): Fileモデルのインスタンス
        filename (_type_): アップロードされたファイルの元の名前

    Returns:
        _type_: セミナーファイルの保存パス
    """
    ext = os.path.splitext(filename)[1]
    return f'seminar_base2/files/{instance.uuid}{ext}'


# ファイルモデル
class File(models.Model):

    uuid = models.UUIDField(
        default=uuid.uuid4,
        unique=True,
        editable=False,
        verbose_name="UUID"
    )

    name = models.CharField(max_length=255, verbose_name="ファイル名", blank=True)
    seminar = models.ForeignKey(
        Seminar, on_delete=models.CASCADE,
        verbose_name="セミナー"
    )
    file = models.FileField(
        upload_to=get_seminar_file_path,
        verbose_name="ファイル"
    )

    class Meta:
        verbose_name = "ファイル"
        verbose_name_plural = "「ファイル」 一覧"

        ordering = ['name']

    def __str__(self):
        return self.name

    def save(self, *args, **kwargs):
        if not self.name:
            self.name = os.path.basename(self.file.name)
        super().save(*args, **kwargs)


# 再設定要求モデル
class ResetRequest(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name="ユーザー"
    )

    # フルネームを表示するためのメソッド
    def full_name(self):
        return f"{self.user.last_name} {self.user.first_name}"
    full_name.short_description = "名前"

    class Meta:
        verbose_name = "再設定要求"
        verbose_name_plural = "「再設定要求」 一覧"

    def __str__(self):
        return self.user.username


# 設定権限なし
class NoSettingPermission(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name="ユーザー"
    )

    # フルネームを表示するためのメソッド
    def full_name(self):
        return f"{self.user.last_name} {self.user.first_name}"
    full_name.short_description = "名前"

    class Meta:
        verbose_name = "設定機能制限"
        verbose_name_plural = "「設定機能制限」 一覧"

    def __str__(self):
        return self.user.username


# ワンタイムパスワードモデル
class OneTimePassword(models.Model):

    user = models.OneToOneField(
        User,
        on_delete=models.CASCADE,
        verbose_name="ユーザー"
    )

    secret_key = models.CharField(max_length=32, verbose_name="シークレットキー")

    last_used_code = models.CharField(
        max_length=6,
        verbose_name="最後に使用したコード",
        blank=True, null=True
    )
    is_enabled = models.BooleanField(default=False, verbose_name="有効化")

    # フルネームを表示するためのメソッド
    def full_name(self):
        return f"{self.user.last_name} {self.user.first_name}"
    full_name.short_description = "名前"

    class Meta:
        verbose_name = "ワンタイムパスワード"
        verbose_name_plural = "「ワンタイムパスワード」 一覧"

    def __str__(self):
        return self.user.username
