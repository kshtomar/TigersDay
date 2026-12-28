// A search worker that answers only its latest request
export class Searcher {
  #id = 0;
  #onReport = null;
  #worker;

  constructor(model) {
    this.#worker = new Worker(`game/search.js?v=${model}`, { type: 'module' });
    this.#worker.onmessage = ({ data }) => {
      if (data.id === this.#id) this.#onReport?.(data);
    };
  }

  start(state, sims, onReport) {
    this.#onReport = onReport;
    this.#worker.postMessage({ id: ++this.#id, state, sims });
  }

  stop() {
    this.#onReport = null;
    this.#worker.postMessage({ id: ++this.#id });
  }

  look(view) {
    this.#worker.postMessage({ view });
  }
}
