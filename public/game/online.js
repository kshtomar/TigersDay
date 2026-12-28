// A room for two browsers over PeerJS. Messages are plain objects.
const STUN = [{ urls: 'stun:stun.l.google.com:19302' }, { urls: 'stun:global.stun.twilio.com:3478' }];
// no I, O, 0 or 1, which read alike
const LETTERS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';
const PROBLEMS = { 'peer-unavailable': 'no such room', 'unavailable-id': 'code taken, host again' };

export class Room {
  #peer = null;
  #friend = null;
  #hosting = false;

  // onGuest: a friend joined the room I host
  constructor({ onStatus, onGuest, onMessage }) {
    Object.assign(this, { onStatus, onGuest, onMessage });
  }

  host() {
    const code = `TIGER-${Array.from({ length: 4 }, () => LETTERS[Math.floor(Math.random() * LETTERS.length)]).join('')}`;
    this.#open(code, () => this.onStatus('hosting', code));
    this.#hosting = true;
    this.#peer.on('connection', friend => this.#meet(friend));
  }

  join(code) {
    this.#open(undefined, () => this.#meet(this.#peer.connect(code.trim().toUpperCase(), { reliable: true })));
  }

  #open(code, onOpen) {
    this.leave();
    this.onStatus('connecting');
    const peer = this.#peer = new Peer(code, { config: { iceServers: STUN } });
    peer.on('open', onOpen);
    peer.on('error', ({ type }) => {
      if (peer === this.#peer) this.onStatus(PROBLEMS[type] ?? 'cannot connect');
    });
  }

  #meet(friend) {
    this.#friend?.close();
    this.#friend = friend;
    friend.on('open', () => {
      this.onStatus('connected');
      if (this.#hosting) this.onGuest();
    });
    friend.on('data', message => this.onMessage(message));
    friend.on('close', () => {
      if (friend !== this.#friend) return;
      this.#friend = null;
      this.onStatus(this.#hosting ? 'hosting' : 'offline');
    });
  }

  // before anyone joins, there is no one to tell
  send(message) {
    if (this.#friend?.open) this.#friend.send(message);
  }

  leave() {
    const [peer, friend] = [this.#peer, this.#friend];
    this.#peer = this.#friend = null;
    this.#hosting = false;
    friend?.close();
    peer?.destroy();
    this.onStatus('offline');
  }
}
