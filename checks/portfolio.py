import os
from playwright.sync_api import sync_playwright, expect
import secrets

URL = os.environ.get('SITE', 'https://ishank-dev-portfolio.vercel.app/')


def test_contact():
    with sync_playwright() as pw:
        browser = pw.chromium.launch(channel=os.getenv('BROWSER_CHANNEL'), headless=True)
        page = browser.new_page(viewport={'width': 390, 'height': 820}, reduced_motion='reduce')
        page.set_default_timeout(60000)
        expect.set_options(timeout=30000)

        assert page.goto(URL, wait_until='commit', timeout=120000).status == 200
        page.get_by_role('button', name='Open portfolio assistant').click()
        page.locator('.assistant-input input').fill('MediAgent')
        page.locator('.assistant-input input').press('Enter')
        expect(page.locator('.assistant-messages')).to_contain_text('owner-only')
        page.get_by_role('button',name='Close assistant').click()
        form = page.locator('form.contact-form')
        form.locator('[name=name]').fill('Inbox verification')
        form.locator('[name=email]').fill('verify-' + secrets.token_hex(5) + '@example.invalid')
        draft = form.locator('[name=message]')
        draft.fill('Temporary delivery check')
        button = form.locator('button[type=submit]')
        status = form.locator('[role=status]')
        for code, expected in [(422,'highlighted'),(429,'limit reached'),(503,'unavailable')]:
            page.route('**/api/contact', lambda r: r.fulfill(status=code, json={'fields':['email']}), times=1)
            button.press('Enter')
            expect(status).to_contain_text(expected)
            expect(draft).to_have_value('Temporary delivery check')
            if code == 422:
                expect(form.locator('[name=email]')).to_have_attribute('aria-invalid','true')
        # Forward the real request but discard the first successful response.
        def lose_reply(route):
            response = route.fetch(timeout=80000)
            assert response.status == 200
            route.abort()
        page.route('**/api/contact', lose_reply, times=1)
        button.press('Enter')
        expect(status).to_contain_text('unconfirmed',timeout=90000)
        button.press('Enter')
        expect(status).to_contain_text('delivered',timeout=90000)
        button.press('Enter')
        expect(status).to_contain_text('withdrawn',timeout=90000)
        browser.close()


if __name__ == '__main__':
    test_contact()
