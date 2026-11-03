import {homeVtvVideos} from './home-vtv-videos.js';
import {heroVtvVideos} from './hero-vtv-videos.js';
import {YouTubePlayer} from './youtube-player.js';

const grid = document.querySelector('#home-vtv-grid');
const dialog = document.querySelector('#home-vtv-dialog');
const failure = dialog.querySelector('#home-vtv-failure');
const player = new YouTubePlayer(dialog.querySelector('#home-vtv-host'), message => {
  failure.textContent = message;
  failure.hidden = false;
});
const playIcon = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="m8 5 11 7-11 7Z" fill="currentColor"/></svg>';
function element(tag, className, text) {
  const node = document.createElement(tag);
  node.className = className;
  if (text) node.textContent = text;
  return node;
}
function setActiveHeroVideo(videoId) {
  for (const slot of document.querySelectorAll('.hero-vtv-slot')) {
    slot.toggleAttribute('data-video-active', slot.querySelector('.hero-vtv-card')?.dataset.homeVtvId === videoId);
  }
}
function openVideo(video) {
  if (!video.embeddable) return;
  // Keep this card still throughout loading/playback; close resumes its existing timeline.
  setActiveHeroVideo(video.youtube_video_id);
  player.clear();
  failure.hidden = true;
  dialog.querySelector('#home-vtv-title').textContent = video.title;
  dialog.querySelector('#home-vtv-credit').textContent = `Nguồn: ${video.source_label} · Kênh đăng: ${video.channel_name}`;
  dialog.querySelector('#home-vtv-original').href = video.youtube_url;
  if (!dialog.open) dialog.showModal();
  player.open(video);
}
for (const video of homeVtvVideos) {
  const card = element('article', 'home-vtv-card');
  const cover = element(video.embeddable ? 'button' : 'a', 'home-vtv-cover');
  cover.setAttribute('aria-label', `${video.embeddable ? 'Xem video' : 'Xem tại nguồn YouTube chính thức'}: ${video.title}`);
  if (video.embeddable) { cover.type = 'button'; cover.setAttribute('aria-haspopup', 'dialog'); }
  else cover.href = video.youtube_url;
  const image = element('img', '');
  image.src = video.thumbnail_url; image.alt = ''; image.width = 1280; image.height = 720;
  image.loading = 'lazy'; image.decoding = 'async'; image.referrerPolicy = 'no-referrer';
  const play = element('span', 'home-vtv-play'); play.innerHTML = playIcon;
  cover.append(image, play);
  const copy = element('div', 'home-vtv-copy');
  const source = element('p', 'home-vtv-source');
  source.append(element('span', '', `Nguồn: ${video.source_label}`), element('span', '', `Kênh đăng: ${video.channel_name}`));
  const watch = element(video.embeddable ? 'button' : 'a', 'btn btn-ink home-vtv-watch', video.embeddable ? 'Xem video' : 'Xem tại nguồn ↗');
  if (video.embeddable) { watch.type = 'button'; watch.setAttribute('aria-haspopup', 'dialog'); }
  else watch.href = video.youtube_url;
  watch.setAttribute('aria-label', `${video.embeddable ? 'Xem video' : 'Xem tại nguồn YouTube chính thức'}: ${video.title}`);
  copy.append(element('p', 'home-vtv-topic', video.topic), element('h3', '', video.title), source, watch);
  card.append(cover, copy); grid.append(card);
  if (video.embeddable) for (const control of [cover, watch]) control.addEventListener('click', () => openVideo(video));
}
// Hero selections are separate; keep the lower section sources and shared player intact.
for (const control of document.querySelectorAll('.hero-vtv-card[data-home-vtv-id]')) {
  const video = heroVtvVideos.find(item => item.youtube_video_id === control.dataset.homeVtvId);
  if (video?.embeddable) control.addEventListener('click', () => openVideo(video));
}
// Escape, the existing close control and backdrop all dispatch close. Stop audio and discard the frame.
dialog.addEventListener('close', () => { player.clear(); failure.hidden = true; setActiveHeroVideo(null); });
