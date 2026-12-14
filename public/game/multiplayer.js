// Online play between two browsers over PeerJS: each move sends the position it leads to
(function (global) {
  'use strict';

  const ICE_SERVERS = [
    { urls: 'stun:stun.l.google.com:19302' },
    { urls: 'stun:global.stun.twilio.com:3478' }
  ];
  // no I, O, 0 or 1, which read alike
  const CODE_CHARS = 'ABCDEFGHJKLMNPQRSTUVWXYZ23456789';

  const other = side => side === 'british' ? 'mysore' : 'british';

  class MultiplayerManager {
    constructor() {
      this.peer = null;
      this.conn = null;
      this.isHost = false;
      this.mySide = 'british';
      this.onStatusChange = null;
      this.onState = null;
      this.onReset = null;
      this.onResign = null;
      this.onError = null;
    }

    // Opens a PeerJS peer, under the room code when hosting
    open(id) {
      this.peer?.destroy();
      this.setStatus('connecting');
      return new Promise((resolve, reject) => {
        this.peer = new Peer(id, { config: { iceServers: ICE_SERVERS } });
        this.peer.on('open', resolve);
        this.peer.on('connection', conn => this.connect(conn));
        this.peer.on('error', err => {
          this.onError(err);
          reject(err);
        });
        this.peer.on('close', () => this.setStatus('offline'));
      });
    }

    async hostGame(side) {
      this.isHost = true;
      this.mySide = side;
      const code = 'TIGER-' + Array.from({ length: 4 }, () => CODE_CHARS[Math.floor(Math.random() * CODE_CHARS.length)]).join('');
      await this.open(code);
      this.setStatus('hosting');
      return code;
    }

    async joinGame(code) {
      this.isHost = false;
      await this.open();
      this.connect(this.peer.connect(code, { reliable: true }));
    }

    connect(conn) {
      this.conn?.close();
      this.conn = conn;
      conn.on('open', () => {
        // the host tells the guest which side it plays
        if (this.isHost) this.send({ type: 'side', side: other(this.mySide) });
        this.setStatus('connected');
      });
      conn.on('data', data => this.receive(data));
      conn.on('close', () => {
        this.setStatus(this.isHost ? 'hosting' : 'offline');
        this.onError('Opponent disconnected.');
      });
      conn.on('error', this.onError);
    }

    receive(data) {
      switch (data.type) {
        case 'side':
          this.mySide = data.side;
          this.setStatus(this.status);
          break;
        case 'state':
          this.onState(data.state);
          break;
        case 'reset':
          this.onReset();
          break;
        case 'resign':
          this.onResign(data.side);
          break;
      }
    }

    // before anyone joins, there is no one to tell
    send(data) {
      if (this.conn?.open) this.conn.send(data);
    }

    sendState(state) {
      this.send({ type: 'state', state });
    }

    sendReset() {
      this.send({ type: 'reset' });
    }

    sendResign(side) {
      this.send({ type: 'resign', side });
    }

    disconnect() {
      this.conn?.close();
      this.conn = null;
      this.peer?.destroy();
      this.peer = null;
      this.setStatus('offline');
    }

    setStatus(status) {
      this.status = status;
      this.onStatusChange?.(status);
    }
  }

  global.MultiplayerManager = MultiplayerManager;
})(self);
