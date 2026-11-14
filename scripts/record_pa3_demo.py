#!/usr/bin/env python3
"""Record real browser actions and assemble local English speech narration.
Run: uv run --project backend python scripts/record_pa3_demo.py
Requires running API/web, macOS say, ffmpeg and Playwright Chromium.
"""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import json
import subprocess
import time
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'deliverables/pa3-demo'
OUT.mkdir(parents=True, exist_ok=True)
SCENES = [
('Meet Mentora', 'Welcome to Mentora, Group Nine’s peer mentoring project. This is our P A three demonstration of one functional group: session booking and mentor availability. The interface uses React and Next J S, the backend uses Python Fast A P I, and the data is persisted in PostgreSQL.'),
('Choose a learner account', 'We begin with a clearly labeled local demo account. This is a synthetic learner identity, not Google sign in. The availability cards come from the Python A P I. All times are shown in Vietnam time. Slots can be available, temporarily held, or booked.'),
('Hold a slot and prepare', 'Selecting a slot creates a real ten minute database hold. The countdown is based on the server expiry time. We add a session topic and a short study brief. The confirm button becomes available only after we have a valid topic and an active hold.'),
('Protect the reservation', 'Now we switch to a second learner. The same slot is marked as held by another learner and cannot be selected. We return to the original account and select our held slot. The backend checks ownership again; the interface is not the only protection.'),
('Confirm the booking', 'We confirm the session. The Python backend locks the slot in a database transaction, validates the hold and saves one confirmed booking. The slot becomes booked, and the new session appears in our booking list with its study brief and a booking reference.'),
('Refresh and export', 'After refreshing the page, the booking is still here. It is stored in PostgreSQL, not in React state or browser local storage. We can download a standard calendar file. This local demo does not generate a Google Meet link, send email, or synchronize an external calendar.'),
('Check private access', 'When we switch to the second learner, the first learner’s booking is absent. The A P I derives identity from an H T T P only session cookie, and PostgreSQL row level security restricts booking records to the session participants. The mentor can view the learner session.'),
('Publish mentor availability', 'The mentor workspace also lets us publish a new future time slot. It is saved through the Python A P I and becomes available to learners. Input validation rejects past dates, and a PostgreSQL constraint rejects overlapping availability for the same mentor.'),
('Cancel and release', 'We return to the original learner and cancel the booked session. A confirmation step helps prevent accidental cancellation. The booking remains in history with a cancelled status, and the slot becomes available again. Other learners can now reserve that time.'),
('Evidence and scope', 'Our Spec Kit artifacts contain the specification, plan, tasks, and verification evidence for this implementation. Seventeen database backed A P I tests pass, including competing reservations, expired holds, cancellation, and private access. The Bun production build and real browser rehearsal pass. Google authentication and external calendar integration remain future work. Thank you for watching Mentora.'),
]

def run(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True).stdout

def duration(path):
    return float(run('ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(path)).strip())

def stamp(seconds):
    ms=round(seconds*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

lengths=[]
for i, (title, text) in enumerate(SCENES):
    aiff=OUT/f'scene-{i:02}.aiff'; wav=OUT/f'scene-{i:02}.wav'
    run('say','-v','Samantha','-r','165','-o',str(aiff),text)
    run('ffmpeg','-y','-loglevel','error','-i',str(aiff),'-af','apad=pad_dur=1.5','-ar','48000','-ac','1',str(wav))
    lengths.append(duration(wav))
    aiff.unlink()
(OUT/'narration.txt').write_text('\n\n'.join(f'{i+1}. {title}\n{text}' for i,(title,text) in enumerate(SCENES))+'\n')
(OUT/'audio-concat.txt').write_text(''.join(f"file 'scene-{i:02}.wav'\n" for i in range(len(SCENES))))
run('ffmpeg','-y','-loglevel','error','-f','concat','-safe','0','-i',str(OUT/'audio-concat.txt'),'-c:a','aac','-b:a','128k',str(OUT/'narration.m4a'))
# Each scene has readable sentence captions, synchronized to the speech duration.
srt=[]; count=1; offset=0
for (title,text), length in zip(SCENES,lengths):
    sentences=text.replace('P A three','PA3').replace('P A I','API').split('. ')
    chars=sum(len(s) for s in sentences)
    elapsed=0
    for sentence in sentences:
        span=(length-1.5)*len(sentence)/max(1,chars)
        srt.append(f'{count}\n{stamp(offset+elapsed)} --> {stamp(offset+elapsed+span)}\n{sentence.rstrip(".")}.\n')
        elapsed+=span;count+=1
    offset+=length
(OUT/'captions.srt').write_text('\n'.join(srt))
print(f'Narration ready: {sum(lengths):.1f} seconds',flush=True)

with sync_playwright() as p:
    browser=p.chromium.launch()
    context=browser.new_context(viewport={'width':1440,'height':1000},record_video_dir=str(OUT/'raw'),record_video_size={'width':1440,'height':1000},accept_downloads=True)
    page=context.new_page()
    started=time.monotonic()
    def scene(i, action):
        print(f'Recording {i+1}: {SCENES[i][0]}',flush=True)
        action()
        target=started+sum(lengths[:i+1])
        page.wait_for_timeout(max(0,(target-time.monotonic())*1000))
    scene(0,lambda: page.goto('http://127.0.0.1:3039/booking'))
    def signin():
        page.get_by_label('Local demo account').select_option('learner-tri')
        expect(page.get_by_role('heading',name='Mentor availability')).to_be_visible()
    scene(1,signin)
    chosen = {}
    def hold():
        slot=page.locator('[data-testid="slot"][data-state="available"]').first
        chosen['label']=slot.get_attribute('aria-label').replace('available','')
        slot.click()
        expect(page.get_by_role('status')).to_contain_text('held for you')
        page.get_by_label('Session topic',exact=True).fill('PA3 demo: Understanding AVL rotations')
        page.get_by_label('Questions for your mentor').fill('I can perform single rotations. Please explain when to use a left-right double rotation.')
    scene(2,hold)
    def contention():
        page.get_by_label('Local demo account').select_option('learner-minh')
        expect(page.locator('[data-testid="slot"][data-state="held"]').first).to_be_disabled()
        page.wait_for_timeout(3000)
        page.get_by_label('Local demo account').select_option('learner-tri')
        page.locator('[data-testid="slot"][data-state="held_by_you"]').first.click()
    scene(3,contention)
    def confirm():
        page.get_by_role('button',name='Confirm booking').click()
        expect(page.get_by_role('status')).to_contain_text('Booking confirmed')
        page.get_by_test_id('booking').filter(has_text='PA3 demo: Understanding AVL rotations').last.scroll_into_view_if_needed()
    scene(4,confirm)
    def reload_export():
        page.reload()
        booking=page.get_by_test_id('booking').filter(has_text='PA3 demo: Understanding AVL rotations').last
        expect(booking).to_contain_text('confirmed');booking.scroll_into_view_if_needed()
        with page.expect_download() as event:
            booking.get_by_role('link',name='Download calendar').click()
        event.value.save_as(str(OUT/'demo-calendar.ics'))
    scene(5,reload_export)
    def privacy():
        page.get_by_label('Local demo account').select_option('learner-minh')
        expect(page.get_by_test_id('booking').filter(has_text='PA3 demo: Understanding AVL rotations')).to_have_count(0)
        page.locator('h2#bookings-title').scroll_into_view_if_needed()
        page.wait_for_timeout(4000)
        page.get_by_label('Local demo account').select_option('mentor-hao')
        page.get_by_test_id('booking').filter(has_text='PA3 demo: Understanding AVL rotations').last.scroll_into_view_if_needed()
    scene(6,privacy)
    def publish():
        future=(datetime.now(timezone.utc)+timedelta(days=25)).astimezone(timezone(timedelta(hours=7))).replace(minute=0,second=0,microsecond=0)
        page.get_by_label('Session start (Vietnam time)').fill(future.strftime('%Y-%m-%dT%H:%M'))
        page.get_by_role('button',name='Publish 60-minute slot').click()
        expect(page.get_by_role('status')).to_contain_text('Availability published')
        page.get_by_role('heading',name='Mentor availability').scroll_into_view_if_needed()
    scene(7,publish)
    def cancel():
        page.get_by_label('Local demo account').select_option('learner-tri')
        booking=page.get_by_test_id('booking').filter(has_text='PA3 demo: Understanding AVL rotations').last
        booking.get_by_role('button',name='Cancel booking').click()
        page.wait_for_timeout(1500)
        booking.get_by_role('button',name='Yes, cancel').click()
        expect(page.get_by_role('status')).to_contain_text('Booking cancelled')
        booking.scroll_into_view_if_needed()
    scene(8,cancel)
    def evidence():
        page.goto('http://127.0.0.1:8039/docs')
        expect(page.get_by_role('heading',name='Mentora PA3 — Session Booking',exact=False)).to_be_visible()
    scene(9,evidence)
    video=page.video
    context.close()
    raw=video.path()
    browser.close()

run('ffmpeg','-y','-loglevel','error','-i',str(raw),'-i',str(OUT/'narration.m4a'),'-i',str(OUT/'captions.srt'),'-map','0:v','-map','1:a','-map','2:s','-c:v','libx264','-preset','fast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart','-t',str(sum(lengths)),str(OUT/'mentora-pa3-demo.mp4'))
(OUT/'video-result.json').write_text(json.dumps({'result':'recorded real browser actions','duration_seconds':duration(OUT/'mentora-pa3-demo.mp4'),'narration':'macOS Samantha English text-to-speech','scenes':[s[0] for s in SCENES]},indent=2)+'\n')
print(str(OUT/'mentora-pa3-demo.mp4'),flush=True)
