#!/usr/bin/env python3
"""Record real browser actions and assemble ElevenLabs Adam English speech narration.
Run: uv run --project backend python scripts/record_pa3_demo.py
Requires running API/web, ElevenLabs authorization, ffmpeg and Playwright Chromium.
"""
from pathlib import Path
from datetime import datetime, timedelta, timezone
import json
import os
import hashlib
import subprocess
import time
from playwright.sync_api import sync_playwright, expect

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / os.getenv('MENTORA_DEMO_OUT', 'deliverables/pa3-demo')
OUT.mkdir(parents=True, exist_ok=True)
SCENES = [('Book a session', "Here's how booking a session works in Mentora. Let's say you're stuck on a topic and want help from a peer mentor."), ('Find a time', "I'll start as a learner. Here are the mentor's open times, all shown in Vietnam time. Let's pick an afternoon session."), ('Share what you need', "That time is now held for me for ten minutes, so I can finish without rushing. I'll add what I want to study, and a quick note about where I'm getting stuck. That gives the mentor something useful to prepare."), ('A fair reservation', "While I'm writing, someone else might want the same time. From their account, it's marked as held and can't be selected. Now I'll switch back and finish my booking."), ('Confirm your session', "Looks good. I'll confirm it. The session appears below with the time, topic, and my note. The calendar above also shows that this time is now booked."), ('Keep your plans handy', "If I refresh the page, my booking is still here. I can also download a calendar file and add the session to my own calendar, so I don't lose track of it."), ('See the right sessions', "A different learner won't see my bookings. When the mentor signs in, they can see the sessions booked with them, including the question I left. So both of us know what we're meeting about."), ('Make time to mentor', "On the mentor side, I can add another time when I'm free. I'll choose a future date and publish it. It shows up in the calendar straight away, ready for a learner to book."), ('When plans change', 'And if my plans change, I can cancel. Mentora asks me to confirm before doing it. The cancelled session stays in my history, and that time becomes available for someone else.'), ('Ready for your next session', "That's the booking flow in Mentora: find a time, tell your mentor what you need, and manage the session afterwards. Simple enough to get back to learning.")]

def run(*args):
    return subprocess.run(args,check=True,capture_output=True,text=True).stdout

def duration(path):
    return float(run('ffprobe','-v','error','-show_entries','format=duration','-of','default=noprint_wrappers=1:nokey=1',str(path)).strip())

def stamp(seconds):
    ms=round(seconds*1000)
    return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'

lengths=[]
for i, (title, text) in enumerate(SCENES):
    wav=OUT/f'scene-{i:02}.wav'
    fingerprint=hashlib.sha256(text.encode()).hexdigest()[:10]
    mp3=OUT/f'adam-{i:02}-{fingerprint}.mp3'
    if not mp3.exists():
        from elevenlabs_narration import generate
        print(f'Generating Adam narration {i+1}/{len(SCENES)}', flush=True)
        generate(text, mp3)
    run('ffmpeg','-y','-loglevel','error','-i',str(mp3),'-af','apad=pad_dur=1.2','-ar','48000','-ac','1',str(wav))
    lengths.append(duration(wav))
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
        span=(length-1.2)*len(sentence)/max(1,chars)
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
        page.get_by_label('Session topic',exact=True).fill('Understanding AVL rotations')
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
        page.get_by_test_id('booking').filter(has_text='Understanding AVL rotations').last.scroll_into_view_if_needed()
    scene(4,confirm)
    def reload_export():
        page.reload()
        booking=page.get_by_test_id('booking').filter(has_text='Understanding AVL rotations').last
        expect(booking).to_contain_text('confirmed');booking.scroll_into_view_if_needed()
        with page.expect_download() as event:
            booking.get_by_role('link',name='Download calendar').click()
        event.value.save_as(str(OUT/'demo-calendar.ics'))
    scene(5,reload_export)
    def privacy():
        page.get_by_label('Local demo account').select_option('learner-minh')
        expect(page.get_by_test_id('booking').filter(has_text='Understanding AVL rotations')).to_have_count(0)
        page.locator('h2#bookings-title').scroll_into_view_if_needed()
        page.wait_for_timeout(4000)
        page.get_by_label('Local demo account').select_option('mentor-hao')
        page.get_by_test_id('booking').filter(has_text='Understanding AVL rotations').last.scroll_into_view_if_needed()
    scene(6,privacy)
    def publish():
        future=(datetime.now(timezone.utc)+timedelta(days=25)).astimezone(timezone(timedelta(hours=7))).replace(minute=0,second=0,microsecond=0)
        existing = page.request.get('http://127.0.0.1:3039/api/slots').json()
        while any(datetime.fromisoformat(s['starts_at']) < future + timedelta(hours=1) and datetime.fromisoformat(s['ends_at']) > future for s in existing):
            future += timedelta(hours=1)
        page.get_by_label('Session start (Vietnam time)').fill(future.strftime('%Y-%m-%dT%H:%M'))
        page.get_by_role('button',name='Publish 60-minute slot').click()
        expect(page.get_by_role('status')).to_contain_text('Availability published')
        page.get_by_role('heading',name='Mentor availability').scroll_into_view_if_needed()
    scene(7,publish)
    def cancel():
        page.get_by_label('Local demo account').select_option('learner-tri')
        booking=page.get_by_test_id('booking').filter(has_text='Understanding AVL rotations').last
        booking.get_by_role('button',name='Cancel booking').click()
        page.wait_for_timeout(1500)
        booking.get_by_role('button',name='Yes, cancel').click()
        expect(page.get_by_role('status')).to_contain_text('Booking cancelled')
        booking.scroll_into_view_if_needed()
    scene(8,cancel)
    def evidence():
        page.goto('http://127.0.0.1:3039/booking')
        expect(page.get_by_role('heading',name='Mentor availability')).to_be_visible()
        page.evaluate('window.scrollTo(0,0)')
    scene(9,evidence)
    video=page.video
    context.close()
    raw=video.path()
    browser.close()

run('ffmpeg','-y','-loglevel','error','-i',str(raw),'-i',str(OUT/'narration.m4a'),'-i',str(OUT/'captions.srt'),'-map','0:v','-map','1:a','-map','2:s','-c:v','libx264','-preset','fast','-crf','24','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k','-c:s','mov_text','-metadata:s:s:0','language=eng','-movflags','+faststart','-t',str(sum(lengths)),str(OUT/'mentora-pa3-demo.mp4'))
(OUT/'video-result.json').write_text(json.dumps({'result':'recorded real browser actions','duration_seconds':duration(OUT/'mentora-pa3-demo.mp4'),'narration':'ElevenLabs Adam English text-to-speech','scenes':[s[0] for s in SCENES]},indent=2)+'\n')
print(str(OUT/'mentora-pa3-demo.mp4'),flush=True)
