import uuid
from datetime import timedelta
from django.utils import timezone
from django.test import TestCase
from django.contrib.auth.models import User
from ..models import Seminar, Members, File, Manager, Guest


# ホームのビューテスト
class IndexViewTests(TestCase):
    def test_index_view(self):
        '''
        ホームのビューのテスト
        '''
        response = self.client.get('/')
        self.assertEqual(response.status_code, 200)


# セミナーリストのビューテスト
class SeminarListViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar = Seminar.objects.create(
            title='Test Seminar',
            description='Test Description',
            content='# Test Content\nTest Content'
        )

    def test_seminar_list_view_not_login(self):
        '''
        セミナーリストのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get('/seminar')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/accounts/login/?next=/seminar')

    def test_seminar_list_view_superuser(self):
        '''
        セミナーリストのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin',
            password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get('/seminar')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')

    def test_seminar_list_view_login_staffuser(self):
        '''
        セミナーリストのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser',
            password='staffpassword',
            is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get('/seminar')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')

    def test_seminar_list_view_login(self):
        '''
        セミナーリストのビューのテスト（ログインしている場合）
        '''
        User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/seminar')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')

    def test_seminar_list_view_login_manager(self):
        '''
        セミナーリストのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar2', description='Test Description2',
            content='# Test Content2\nTest Content2'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/seminar')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')

    def test_seminar_list_view_query(self):
        '''
        セミナーリストのビューのテスト（ログインしている場合，クエリ）
        '''
        User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/seminar?query=Test')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')

    def test_seminar_list_view_page_number(self):
        '''
        セミナーリストのビュー（ログインしている場合，ページ：数字）
        '''
        User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/seminar?page=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')

    def test_seminar_list_view_page_invalid(self):
        '''
        セミナーリストのビュー（ログインしている場合，ページ：無効な値）
        '''
        User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/seminar?page=abc')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'seminar_list.html')


# レクチャーリストのビューテスト
class LectureListViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーとレクチャーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar1',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar2',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar3',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=False
        )

    def test_lecture_list_view_not_login(self):
        '''
        レクチャーリストのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/lecture/{self.seminar1.uuid}'
        )

    def test_lecture_list_view_login_superuser(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin',
            password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'lecture_list.html')

    def test_lecture_list_view_login_staffuser(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser',
            password='staffpassword',
            is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_lecture_list_view_login_not_member(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，受講者ではないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_lecture_list_view_login_member(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，受講者であるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'lecture_list.html')

    def test_lecture_list_view_no_seminar(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，受講者であるユーザー，存在しないセミナー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/lecture/abcdefg')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_lecture_list_view_login_manager(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'lecture_list.html')

    def test_lecture_list_view_login_no_manager(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_lecture_list_view_private_seminar(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，受講者であるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_lecture_list_view_private_seminar_manager(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_lecture_list_view_superuser(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin',
            password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/lecture/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'lecture_list.html')

    def test_lecture_list_view_staffuser(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser',
            password='staffpassword',
            is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/lecture/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_lecture_list_view_guest_access(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，ゲストであるユーザー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='guestuser', password='guestpassword')

        response = self.client.get(f'/lecture/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'lecture_list.html')

    def test_lecture_list_view_guest_access_private_seminar(self):
        '''
        レクチャーリストのビューのテスト（ログインしている場合，ゲストであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='guestuser', password='guestpassword')

        response = self.client.get(f'/lecture/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)


# ドキュメントのビューテスト
class DocumentViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーとレクチャーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar1',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar2',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar3',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=False
        )

    def test_doc_view_not_login(self):
        '''
        ドキュメントのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/doc/{self.seminar1.uuid}?lec=1'
        )

    def test_doc_view_login_superuser(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin',
            password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

    def test_doc_view_login_staffuser(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser',
            password='staffpassword',
            is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_doc_view_login_not_member(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，受講者ではないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_doc_view_login_member(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，受講者であるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

    def test_doc_view_no_seminar(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，受講者であるユーザー, 存在しないセミナー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/doc/abcdefg?lec=0')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_doc_view_no_lecture(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，受講者であるユーザー, 存在しないレクチャー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=0')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_doc_view_login_manager(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

    def test_doc_view_login_no_manager(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser',
            password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_doc_view_progress_manage_off(self):
        '''
        ドキュメントのビューのテスト（進捗の更新，管理機能オフ）
        '''
        seminar1 = Seminar.objects.create(
            title='Test Seminar1',
            description='Test Description1',
            content='# Test Content1\nTest Content1',
            manage=False,
            public=True
        )

        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        member = Members.objects.create(user=user, seminar=seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

        member.refresh_from_db()
        self.assertEqual(member.progress, 0)
        self.assertIsNone(member.last_access)

    def test_doc_view_progress_manage_on(self):
        '''
        ドキュメントのビューのテスト（進捗の更新，管理機能オン）
        '''
        seminar2 = Seminar.objects.create(
            title='Test Seminar2',
            description='Test Description2',
            content='# Test Content2\nTest Content2',
            manage=True,
            public=True
        )

        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        member = Members.objects.create(user=user, seminar=seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{seminar2.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

        member.refresh_from_db()
        self.assertEqual(member.progress, 1)
        self.assertIsNotNone(member.last_access)

    def test_doc_view_private_seminar_superuser(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/doc/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

    def test_doc_view_private_seminar_staffuser(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/doc/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_doc_view_private_seminar(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，受講者であるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_doc_view_private_seminar_manager(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/doc/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_doc_view_guest_access(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，ゲストであるユーザー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='guestuser', password='guestpassword')

        response = self.client.get(f'/doc/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'document.html')

    def test_doc_view_guest_access_private_seminar(self):
        '''
        ドキュメントのビューのテスト（ログインしている場合，ゲストであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='guestuser', password='guestpassword')

        response = self.client.get(f'/doc/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)


# 印刷セミナーリストのビューテスト
class PrintListViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        Seminar.objects.create(
            title='Test Seminar',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )

    def test_print_list_view_not_login(self):
        '''
        印刷セミナーリストのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get('/print-list')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/accounts/login/?next=/print-list')

    def test_print_list_view_login_superuser(self):
        '''
        印刷セミナーリストのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get('/print-list')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print_list.html')

    def test_print_list_view_login_staffuser(self):
        '''
        印刷セミナーリストのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get('/print-list')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print_list.html')

    def test_print_list_view_login(self):
        '''
        印刷セミナーリストのビューのテスト（ログインしている場合）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/print-list')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print_list.html')


# 印刷のビューテスト
class PrintViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーとレクチャーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar1',
            description='Test Description1',
            content='# Test Content1\nTest Content1',
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar2',
            description='Test Description2',
            content='# Test Content2\nTest Content2',
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar3',
            description='Test Description3',
            content='# Test Content3\nTest Content3',
            public=False
        )

    def test_print_view_not_login(self):
        '''
        印刷のビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/print/{self.seminar1.uuid}'
        )

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/print/{self.seminar1.uuid}?lec=1'
        )

    def test_print_view_login_superuser(self):
        '''
        印刷のビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

    def test_print_view_login_staffuser(self):
        '''
        印刷のビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_print_view_login_not_member(self):
        '''
        印刷のビューのテスト（ログインしている場合，受講者ではないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_print_view_login_member(self):
        '''
        印刷のビューのテスト（ログインしている場合，受講者であるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

    def test_print_view_no_seminar(self):
        '''
        印刷のビューのテスト（ログインしている場合，受講者であるユーザー, 存在しないセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/print/abcdefg')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_print_view_no_lecture(self):
        '''
        印刷のビューのテスト（ログインしている場合，受講者であるユーザー, 存在しないレクチャー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=0')
        self.assertEqual(response.status_code, 404)
        self.assertTemplateUsed(response, '404.html')

    def test_print_view_login_manager(self):
        '''
        印刷のビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

    def test_print_view_login_not_manager(self):
        '''
        印刷のビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_print_view_private_seminar_superuser(self):
        '''
        印刷のビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/print/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

        response = self.client.get(f'/print/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

    def test_print_view_private_seminar_staffuser(self):
        '''
        印刷のビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/print/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_print_view_private_seminar(self):
        '''
        印刷のビューのテスト（ログインしている場合，受講者であるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_print_view_private_seminar_manager(self):
        '''
        印刷のビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/print/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)

    def test_print_view_guest_access(self):
        '''
        印刷のビューのテスト（ログインしている場合，ゲストであるユーザー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='guestuser', password='guestpassword')

        response = self.client.get(f'/print/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

        response = self.client.get(f'/print/{self.seminar1.uuid}?lec=1')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'print.html')

    def test_print_view_guest_access_private_seminar(self):
        '''
        印刷のビューのテスト（ログインしている場合，ゲストであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='guestuser', password='guestpassword')

        response = self.client.get(f'/print/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

        response = self.client.get(f'/print/{self.seminar3.uuid}?lec=1')
        self.assertEqual(response.status_code, 403)


# ファイルプロテクトのテスト
class ProtectFileTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar1',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar2',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar3',
            description='Test Description',
            content='# Test Content\nTest Content',
            public=False
        )
        self.file = File.objects.create(
            seminar=self.seminar1,
            name='Test File',
            file='test.txt'
        )

    def test_protect_file_not_login(self):
        '''
        ファイルが保護されているかのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/file/{self.file.uuid}'
        )

    def test_protect_file_login_superuser(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 200)

    def test_protect_file_login_staffuser(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_protect_file_login_not_member(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，受講者ではないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_protect_file_login_member(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，受講者であるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 200)

    def test_protect_file_direct_access(self):
        '''
        ファイルに直接アクセスした場合のテスト
        '''
        response = self.client.get(
            f'/media/seminar_base2/files/{self.file.name}'
        )
        self.assertEqual(response.status_code, 404)

    def test_protect_file_login_manager(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 200)

    def test_protect_file_login_not_manager(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_protect_file_private_seminar_superuser(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 200)

    def test_protect_file_private_seminar_staffuser(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_protect_file_private_seminar(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，受講者であるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_protect_file_private_seminar_manager(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_protect_file_guest_access(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，ゲストであるユーザー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='guestuser', password='guestpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 200)

    def test_protect_file_guest_access_private_seminar(self):
        '''
        ファイルが保護されているかのテスト（ログインしている場合，ゲストであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='guestuser', password='guestpassword'
        )
        Guest.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='guestuser', password='guestpassword')
        response = self.client.get(f'/file/{self.file.uuid}')
        self.assertEqual(response.status_code, 403)


# マネージャーリストページのビューテスト
class ManagerListViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )

    def test_manager_list_view_not_login(self):
        '''
        マネージリストページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get('/manager')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(response, '/accounts/login/?next=/manager')

    def test_manager_list_view_login_superuser(self):
        '''
        マネージリストページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get('/manager')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manage_list.html')

    def test_manager_list_view_login_staffuser(self):
        '''
        マネージリストページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get('/manager')
        self.assertEqual(response.status_code, 403)

    def test_manager_list_view_login(self):
        '''
        マネージリストページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/manager')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manage_list.html')

    def test_manager_list_view_login_not_manager(self):
        '''
        マネージリストページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get('/manager')
        self.assertEqual(response.status_code, 403)


# マネージャーページのビューテスト
class ManagerViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )

    def test_manager_view_not_login(self):
        '''
        マネージャーページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/manager/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/{self.seminar1.uuid}'
        )

    def test_manager_view_login_superuser(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/manager/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager.html')

    def test_manager_view_login_staffuser(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/manager/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_view_login_not_manager(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_view_login_manager(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager.html')

    def test_manager_view_private_seminar(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_view_superuser(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(f'/manager/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager.html')

    def test_manager_view_staffuser(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(f'/manager/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_view_no_manage(self):
        '''
        マネージャーページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)


# マネージャー進捗管理ページのビューテスト
class ManagerProgressViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )

    def test_manager_progress_view_not_login(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/manager/progress/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/progress/{self.seminar1.uuid}'
        )

    def test_manager_progress_view_login_superuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/manager/progress/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_progress.html')

    def test_manager_progress_view_login_staffuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/manager/progress/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_login_not_manager(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/progress/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_login_manager(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/progress/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_progress.html')

    def test_manager_progress_view_private_seminar(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/progress/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_superuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(f'/manager/progress/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_progress.html')

    def test_manager_progress_view_staffuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(f'/manager/progress/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_no_manage(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/progress/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)


# マネージャーリクエスト管理ページのビューテスト
class ManagerRequestViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )

    def test_manager_request_view_not_login(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/manager/request/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/request/{self.seminar1.uuid}'
        )

    def test_manager_request_view_login_superuser(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/manager/request/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_request.html')

    def test_manager_request_view_login_staffuser(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/manager/request/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_request_view_login_not_manager(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/request/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_request_view_login_manager(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/request/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_request.html')

    def test_manager_request_view_private_seminar(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/request/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_request_view_superuser(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(f'/manager/request/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_request.html')

    def test_manager_request_view_staffuser(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(f'/manager/request/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_manager_request_view_no_manage(self):
        '''
        マネージャーリクエストページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/manager/request/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)


# マネージャーリクエストリセットページのビューテスト
class ManagerRequestResetViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )
        self.user = User.objects.create_user(
            username='testuser10', password='testpassword'
        )
        Members.objects.create(
            user=self.user,
            seminar=self.seminar1,
            request=True
        )
        Members.objects.create(
            user=self.user,
            seminar=self.seminar2,
            request=True
        )
        Members.objects.create(
            user=self.user,
            seminar=self.seminar3,
            request=True
        )
        Members.objects.create(
            user=self.user,
            seminar=self.seminar4,
            request=True
        )

    def test_manager_request_view_not_login(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.post(
            f'/manager/request/reset/{self.seminar1.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/request/reset/{self.seminar1.uuid}/{self.user.username}'   # noqa: E501
        )
        member = Members.objects.get(user=self.user, seminar=self.seminar1)
        self.assertTrue(member.request)

    def test_manager_request_view_login_superuser(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.post(
            f'/manager/request/reset/{self.seminar1.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 302)
        member = Members.objects.get(user=self.user, seminar=self.seminar1)
        self.assertFalse(member.request)

    def test_manager_request_view_login_staffuser(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.post(
            f'/manager/request/reset/{self.seminar1.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 403)
        member = Members.objects.get(user=self.user, seminar=self.seminar3)
        self.assertTrue(member.request)

    def test_manager_request_view_login_not_manager(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(
            f'/manager/request/reset/{self.seminar1.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 403)
        member = Members.objects.get(user=self.user, seminar=self.seminar1)
        self.assertTrue(member.request)

    def test_manager_request_view_login_manager(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(
            f'/manager/request/reset/{self.seminar1.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 302)
        member = Members.objects.get(user=self.user, seminar=self.seminar1)
        self.assertFalse(member.request)

    def test_manager_request_view_private_seminar(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(
            f'/manager/request/reset/{self.seminar3.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 403)
        member = Members.objects.get(user=self.user, seminar=self.seminar3)
        self.assertTrue(member.request)

    def test_manager_request_view_superuser(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.post(
            f'/manager/request/reset/{self.seminar3.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 302)
        member = Members.objects.get(user=self.user, seminar=self.seminar3)
        self.assertFalse(member.request)

    def test_manager_request_view_staffuser(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.post(
            f'/manager/request/reset/{self.seminar3.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 403)
        member = Members.objects.get(user=self.user, seminar=self.seminar3)
        self.assertTrue(member.request)

    def test_manager_request_view_no_manage(self):
        '''
        マネージャーリクエストリセットページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.post(
            f'/manager/request/reset/{self.seminar4.uuid}/{self.user.username}'
        )
        self.assertEqual(response.status_code, 404)
        member = Members.objects.get(user=self.user, seminar=self.seminar4)
        self.assertTrue(member.request)


# マネージャーリクエストリアルタイムページのビューテスト
class ManagerRequestRealtimeViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )

    def test_manager_progress_view_not_login(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(
            f'/manager/request/realtime/{self.seminar1.uuid}'
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/request/realtime/{self.seminar1.uuid}'  # noqa: E501
        )

    def test_manager_progress_view_login_superuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(
            f'/manager/request/realtime/{self.seminar1.uuid}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_request_realtime.html')

    def test_manager_progress_view_login_staffuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(
            f'/manager/request/realtime/{self.seminar1.uuid}'
        )
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_login_not_manager(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/manager/request/realtime/{self.seminar1.uuid}'
        )
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_login_manager(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/manager/request/realtime/{self.seminar1.uuid}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_request_realtime.html')

    def test_manager_progress_view_private_seminar(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/manager/request/realtime/{self.seminar3.uuid}'
        )
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_superuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(
            f'/manager/request/realtime/{self.seminar3.uuid}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manager_request_realtime.html')

    def test_manager_progress_view_staffuser(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(
            f'/manager/request/realtime/{self.seminar3.uuid}'
        )
        self.assertEqual(response.status_code, 403)

    def test_manager_progress_view_no_manage(self):
        '''
        マネージャー進捗管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/manager/request/realtime/{self.seminar4.uuid}'
        )
        self.assertEqual(response.status_code, 404)


# 参加受付ページのビューテスト
class JoinViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True,
            join_flag=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True,
            join_flag=False
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False,
            join_flag=True
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True,
            join_flag=True
        )
        self.seminar5 = Seminar.objects.create(
            title='Test Seminar 5',
            description='Test Description 5',
            content='# Test Content 5\nTest Content 5',
            manage=True,
            public=True,
            join_flag=False
        )

    def test_join_view_not_login(self):
        '''
        参加受付ページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/lecture/join/{self.seminar1.uuid}'
        )

    def test_join_view_login(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_private_seminar(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，非公開セミナー）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_no_manage(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，管理機能オフのセミナー）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_superuser(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_staffuser(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_superuser_private_seminar(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，スーパーユーザー，非公開セミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/lecture/join/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_staffuser_private_seminar(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，スタッフユーザー，非公開セミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/lecture/join/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_superuser_no_manage(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，スーパーユーザー，管理機能オフのセミナー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/lecture/join/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_staffuser_no_manage(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，スタッフユーザー，管理機能オフのセミナー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')

        response = self.client.get(f'/lecture/join/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_login_not_manager(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_login_manager(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_login_manager_private_seminar(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_login_manager_no_manage(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_login_manager_superuser(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，スーパーユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_login_manager_member(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，メンバーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'join.html')

    def test_join_view_login_manager_member_no_public(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，メンバーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_view_login_manager_member_no_manage(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，メンバーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_view_login_member_join_flag_false(self):
        '''
        参加受付ページのビューのテスト（ログインしている場合，メンバーであるユーザー，参加受付フラグオフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar5)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(f'/lecture/join/{self.seminar5.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'join.html')


# 参加受付処理ページのビューのテスト
class JoinProcessViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True,
            join_flag=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True,
            join_flag=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False,
            join_flag=True
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True,
            join_flag=True
        )
        self.seminar5 = Seminar.objects.create(
            title='Test Seminar 5',
            description='Test Description 5',
            content='# Test Content 5\nTest Content 5',
            manage=True,
            public=True,
            join_flag=False
        )
        self.test_uuid1 = uuid.uuid4()
        Members.objects.create(
            user=User.objects.create_user(
                username='membertestuser', password='testpassword'
            ),
            seminar=self.seminar1,
            join_uuid=self.test_uuid1,
            join_issued_at=timezone.now()
        )
        self.test_uuid2 = uuid.uuid4()
        Members.objects.create(
            user=User.objects.create_user(
                username='membertestuser2', password='testpassword'
            ),
            seminar=self.seminar2,
            join_uuid=self.test_uuid2,
            join_issued_at=timezone.now()
        )
        self.test_uuid3 = uuid.uuid4()
        Members.objects.create(
            user=User.objects.create_user(
                username='membertestuser3', password='testpassword'
            ),
            seminar=self.seminar3,
            join_uuid=self.test_uuid3,
            join_issued_at=timezone.now()
        )
        self.test_uuid4 = uuid.uuid4()
        Members.objects.create(
            user=User.objects.create_user(
                username='membertestuser4', password='testpassword'
            ),
            seminar=self.seminar4,
            join_uuid=self.test_uuid4,
            join_issued_at=timezone.now()
        )
        self.test_uuid5 = uuid.uuid4()
        Members.objects.create(
            user=User.objects.create_user(
                username='membertestuser5', password='testpassword'
            ),
            seminar=self.seminar5,
            join_uuid=self.test_uuid5,
            join_issued_at=timezone.now()
        )

    def test_join_process_view_not_login(self):
        '''
        参加受付処理ページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.post(
            f'/join/{self.seminar1.uuid}?id={self.test_uuid1}'
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/join/{self.seminar1.uuid}?id={self.test_uuid1}'    # noqa: E501
        )

    def test_join_process_view_login(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/join/{self.seminar1.uuid}?id={self.test_uuid1}'
        )
        self.assertEqual(response.status_code, 403)

    def test_join_process_view_public_seminar_member(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，公開セミナー，メンバー権限）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Members.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/join/{self.seminar1.uuid}?id={self.test_uuid1}'
        )
        self.assertEqual(response.status_code, 403)

    def test_join_process_view_public_seminar_manager(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，公開セミナー，マネージャー権限）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')

        response = self.client.get(
            f'/join/{self.seminar1.uuid}?id={self.test_uuid1}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'join_process.html')

    def test_join_process_view_private_seminar_manager(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，非公開セミナー，マネージャー権限）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')
        self.client.get(f'/lecture/join/{self.seminar3.uuid}')
        response = self.client.get(
            f'/join/{self.seminar3.uuid}?id={self.test_uuid3}'
        )
        self.assertEqual(response.status_code, 403)

    def test_join_process_view_no_manage_seminar_manager(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，管理機能オフのセミナー，マネージャー権限）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')
        self.client.get(f'/lecture/join/{self.seminar4.uuid}')

        response = self.client.get(
            f'/join/{self.seminar4.uuid}?id={self.test_uuid4}'
        )
        self.assertEqual(response.status_code, 404)

    def test_join_process_view_public_seminar_superuser(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，公開セミナー，スーパーユーザー権限）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')

        response = self.client.get(
            f'/join/{self.seminar1.uuid}?id={self.test_uuid1}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'join_process.html')

    def test_join_process_view_private_seminar_superuser(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，非公開セミナー，スーパーユーザー権限）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(
            f'/join/{self.seminar3.uuid}?id={self.test_uuid3}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'join_process.html')

    def test_join_process_view_no_manage_seminar_superuser(self):
        '''
        参加受付処理ページのビューのテスト（ログインしている場合，管理機能オフのセミナー，スーパーユーザー権限）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(
            f'/join/{self.seminar4.uuid}?id={self.test_uuid4}'
        )
        self.assertEqual(response.status_code, 404)

    def test_join_process_view_public_seminar_no_code(self):
        '''
        参加受付処理ページのビューのテスト（管理者権限，公開セミナー，コードなし）
        '''
        user = User.objects.create_superuser(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'message.html')

    def test_join_process_view_public_seminar_expired_code(self):
        '''
        参加受付処理ページのビューのテスト（管理者権限，公開セミナー，有効期限切れの参加受付コード）
        '''
        user = User.objects.create_superuser(
            username='testuser', password='testpassword'
        )
        member = Members.objects.create(
            user=user,
            seminar=self.seminar1,
            join_issued_at=timezone.now() - timedelta(days=2),
            join_uuid=uuid.uuid4()
        )
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(
            f'/join/{self.seminar1.uuid}?id={member.join_uuid}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'message.html')

    def test_join_process_view_public_seminar_join_flag_false(self):
        '''
        参加受付処理ページのビューのテスト（管理者権限，公開セミナー，参加受付フラグオフ）
        '''
        user = User.objects.create_superuser(
            username='testuser', password='testpassword'
        )
        member = Members.objects.create(
            user=user,
            seminar=self.seminar5,
            join_issued_at=timezone.now(),
            join_uuid=uuid.uuid4()
        )
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(
            f'/join/{self.seminar5.uuid}?id={member.join_uuid}'
        )
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'message.html')


# 参加受付管理ページのビューのテスト
class JoinManageViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )

    def test_join_manage_view_not_login(self):
        '''
        参加受付管理ページのビューのテスト（ログインしていない場合）
        '''
        response = self.client.get(f'/manager/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/join/{self.seminar1.uuid}'
        )

    def test_join_manage_view_login(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合）
        '''
        User.objects.create_user(
            username='testuser', password='testpassword'
        )
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/manager/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_manage_view_login_manager(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/manager/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manage_join.html')

    def test_join_manage_view_login_manager_private_seminar(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，非公開セミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/manager/join/{self.seminar3.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_manage_view_login_manager_no_manage(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(f'/manager/join/{self.seminar4.uuid}')
        self.assertEqual(response.status_code, 404)

    def test_join_manage_view_login_superuser(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(f'/manager/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manage_join.html')

    def test_join_manage_view_login_staffuser(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.get(f'/manager/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 403)

    def test_join_manage_view_login_not_manager(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.get(
            f'/manager/join/{self.seminar1.uuid}'
        )
        self.assertEqual(response.status_code, 403)

    def test_join_manage_view_login_manager_superuser(self):
        '''
        参加受付管理ページのビューのテスト（ログインしている場合，マネージャーであるユーザー，スーパーユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar1)
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.get(f'/manager/join/{self.seminar1.uuid}')
        self.assertEqual(response.status_code, 200)
        self.assertTemplateUsed(response, 'manage_join.html')


# 参加受付管理ページの受付解除処理のビューのテスト
class JoinManageResetViewTests(TestCase):
    def setUp(self):
        '''
        テスト用のセミナーを作成する
        '''
        self.seminar1 = Seminar.objects.create(
            title='Test Seminar 1',
            description='Test Description 1',
            content='# Test Content 1\nTest Content 1',
            manage=True,
            public=True
        )
        self.seminar2 = Seminar.objects.create(
            title='Test Seminar 2',
            description='Test Description 2',
            content='# Test Content 2\nTest Content 2',
            manage=True,
            public=True
        )
        self.seminar3 = Seminar.objects.create(
            title='Test Seminar 3',
            description='Test Description 3',
            content='# Test Content 3\nTest Content 3',
            manage=True,
            public=False
        )
        self.seminar4 = Seminar.objects.create(
            title='Test Seminar 4',
            description='Test Description 4',
            content='# Test Content 4\nTest Content 4',
            manage=False,
            public=True
        )
        self.sample_user = User.objects.create_user(
            username='sampleuser', password='samplepassword'
        )
        Members.objects.create(
            user=self.sample_user,
            seminar=self.seminar1,
            join=True
        )

    def test_join_manage_reset_view_not_login(self):
        '''
        参加受付管理ページの受付解除処理のビューのテスト（ログインしていない場合）
        '''
        response = self.client.post(
            f'/manager/join/reset/{self.seminar1.uuid}/{self.sample_user.username}'  # noqa: E501
        )
        self.assertEqual(response.status_code, 302)
        self.assertRedirects(
            response,
            f'/accounts/login/?next=/manager/join/reset/{self.seminar1.uuid}/{self.sample_user.username}'  # noqa: E501
        )

    def test_join_manage_reset_view_login_manager(self):
        '''
        参加受付管理ページの受付解除処理のビューのテスト（ログインしている場合，マネージャーであるユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar3)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(
            f'/manager/join/reset/{self.seminar3.uuid}/{self.sample_user.username}'  # noqa: E501
        )
        self.assertEqual(response.status_code, 403)

    def test_join_manage_reset_view_login_manager_no_manage(self):
        '''
        参加受付管理ページの受付解除処理のビューのテスト（ログインしている場合，マネージャーであるユーザー，管理機能オフのセミナー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar4)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(
            f'/manager/join/reset/{self.seminar4.uuid}/{self.sample_user.username}'  # noqa: E501
        )
        self.assertEqual(response.status_code, 404)

    def test_join_manage_reset_view_login_superuser(self):
        '''
        参加受付管理ページの受付解除処理のビューのテスト（ログインしている場合，スーパーユーザー）
        '''
        User.objects.create_superuser(
            username='admin', password='adminpassword'
        )
        self.client.login(username='admin', password='adminpassword')
        response = self.client.post(
            f'/manager/join/reset/{self.seminar1.uuid}/{self.sample_user.username}'  # noqa: E501
        )
        self.assertEqual(response.status_code, 302)

    def test_join_manage_reset_view_login_staffuser(self):
        '''
        参加受付管理ページの受付解除処理のビューのテスト（ログインしている場合，スタッフユーザー）
        '''
        User.objects.create_user(
            username='staffuser', password='staffpassword', is_staff=True
        )
        self.client.login(username='staffuser', password='staffpassword')
        response = self.client.post(
            f'/manager/join/reset/{self.seminar1.uuid}/{self.sample_user.username}'  # noqa: E501
        )
        self.assertEqual(response.status_code, 403)

    def test_join_manage_reset_view_login_not_manager(self):
        '''
        参加受付管理ページの受付解除処理のビューのテスト（ログインしている場合，マネージャーでないユーザー）
        '''
        user = User.objects.create_user(
            username='testuser', password='testpassword'
        )
        Manager.objects.create(user=user, seminar=self.seminar2)
        self.client.login(username='testuser', password='testpassword')
        response = self.client.post(
            f'/manager/join/reset/{self.seminar1.uuid}/{self.sample_user.username}'  # noqa: E501
        )
        self.assertEqual(response.status_code, 403)
