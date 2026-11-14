"""Capture planned main/alternative prototype screens from a running Next server."""
import os
from pathlib import Path
from playwright.sync_api import sync_playwright

BASE = os.getenv('PROTOTYPE_ORIGIN', 'http://127.0.0.1:3040')
OUT = Path(__file__).resolve().parents[1] / 'docs/analysis-and-design/screenshots/pa3'
OUT.mkdir(parents=True, exist_ok=True)
CASES = ['01','02','04','05','06','07','08','09','10','11']
with sync_playwright() as p:
    browser = p.chromium.launch()
    context = browser.new_context(viewport={'width':1440, 'height':1100}, device_scale_factor=1)
    page = context.new_page()
    for number in CASES:
        for state, suffix in [('main', 'main'), ('alternative', 'alt')]:
            page.goto(f'{BASE}/pa3-prototypes?uc=UC-{number}&state={state}', wait_until='networkidle')
            page.get_by_role('heading', level=1).wait_for()
            assert page.locator('main').get_by_text('Planned interactions only', exact=False).count() == 1
            if state == 'alternative':
                assert page.locator('main').get_by_role('alert').is_visible()
            path = OUT / f'uc-{number}-{suffix}.png'
            page.screenshot(path=str(path), full_page=True)
            print(path.name)
    # One interaction check per distinct form or stateful workspace.
    page.goto(f'{BASE}/pa3-prototypes?uc=UC-01')
    page.get_by_role('button', name='Continue with Google (preview)').click()
    assert page.get_by_text('Account selected', exact=True).is_visible()
    page.get_by_role('button', name='Save and open workspace').click()
    assert page.get_by_role('status').is_visible()
    page.goto(f'{BASE}/pa3-prototypes?uc=UC-02')
    page.get_by_role('button', name='View mentor profile').click()
    assert page.get_by_role('heading', name='Your learning goals, in focus.').is_visible()
    page.goto(f'{BASE}/pa3-prototypes?uc=UC-04')
    page.get_by_label('Academic notepad').fill('Updated notes in the prototype')
    page.get_by_role('button', name='Save notes', exact=True).click()
    assert page.get_by_role('status').is_visible()
    page.get_by_role('button', name='Add rotation sketch').click()
    assert page.get_by_text('Left rotation at 10 → right rotation at 30').is_visible()
    page.goto(f'{BASE}/pa3-prototypes?uc=UC-05')
    page.get_by_role('button', name='Tap to reveal the flashcard answer').click()
    assert page.get_by_role('button', name='The left subtree is heavy', exact=False).is_visible()
    page.goto(f'{BASE}/pa3-prototypes?uc=UC-08')
    page.get_by_role('button', name='4 stars', exact=True).click()
    assert page.get_by_role('button', name='4 stars', exact=True).get_attribute('aria-pressed') == 'true'
    page.goto(f'{BASE}/pa3-prototypes?uc=UC-10&state=alternative')
    page.get_by_role('button', name='Save decision (preview)').click()
    assert page.get_by_role('status').is_visible()
    browser.close()
print('20 screenshots captured; prototype interaction checks passed.')
