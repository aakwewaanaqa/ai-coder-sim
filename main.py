"""AI Agent Coding Simulator - Looks like an AI is writing code in a movie."""

import random
import time
from collections import deque
from datetime import datetime

from rich.console import Console, Group
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.syntax import Syntax
from rich.table import Table
from rich.text import Text

console = Console()

# --- Code snippets that agents "write" ---

CODE_SNIPPETS = [
    (
        "python",
        "neural_network.py",
        '''\
class NeuralNetwork:
    def __init__(self, layers: list[int], activation: str = "relu"):
        self.weights = []
        self.biases = []
        self.activation = self._get_activation(activation)
        for i in range(len(layers) - 1):
            w = np.random.randn(layers[i], layers[i+1]) * np.sqrt(2.0 / layers[i])
            b = np.zeros((1, layers[i+1]))
            self.weights.append(w)
            self.biases.append(b)

    def forward(self, X: np.ndarray) -> np.ndarray:
        self.cache = [X]
        for i, (w, b) in enumerate(zip(self.weights, self.biases)):
            z = self.cache[-1] @ w + b
            a = self.activation(z) if i < len(self.weights) - 1 else self._softmax(z)
            self.cache.append(a)
        return self.cache[-1]

    def backward(self, y_true: np.ndarray, lr: float = 0.001):
        m = y_true.shape[0]
        delta = self.cache[-1] - y_true
        for i in reversed(range(len(self.weights))):
            dw = self.cache[i].T @ delta / m
            db = np.sum(delta, axis=0, keepdims=True) / m
            if i > 0:
                delta = (delta @ self.weights[i].T) * self._relu_deriv(self.cache[i])
            self.weights[i] -= lr * dw
            self.biases[i] -= lr * db
''',
    ),
    (
        "python",
        "quantum_processor.py",
        '''\
class QuantumCircuit:
    def __init__(self, n_qubits: int):
        self.n_qubits = n_qubits
        self.state = np.zeros(2**n_qubits, dtype=complex)
        self.state[0] = 1.0
        self.gates: list[QuantumGate] = []

    def hadamard(self, qubit: int) -> "QuantumCircuit":
        H = np.array([[1, 1], [1, -1]]) / np.sqrt(2)
        self._apply_gate(H, qubit)
        self.gates.append(QuantumGate("H", qubit))
        return self

    def cnot(self, control: int, target: int) -> "QuantumCircuit":
        for i in range(2**self.n_qubits):
            if (i >> control) & 1:
                j = i ^ (1 << target)
                self.state[i], self.state[j] = self.state[j], self.state[i]
        self.gates.append(QuantumGate("CNOT", control, target))
        return self

    def measure(self) -> dict[str, float]:
        probabilities = np.abs(self.state) ** 2
        results = {}
        for i, p in enumerate(probabilities):
            if p > 1e-10:
                bitstring = format(i, f"0{self.n_qubits}b")
                results[bitstring] = round(float(p), 6)
        return results
''',
    ),
    (
        "rust",
        "memory_allocator.rs",
        '''\
pub struct BumpAllocator {
    heap_start: usize,
    heap_end: usize,
    next: usize,
    allocations: usize,
}

impl BumpAllocator {
    pub const fn new() -> Self {
        BumpAllocator {
            heap_start: 0,
            heap_end: 0,
            next: 0,
            allocations: 0,
        }
    }

    pub unsafe fn init(&mut self, heap_start: usize, heap_size: usize) {
        self.heap_start = heap_start;
        self.heap_end = heap_start + heap_size;
        self.next = heap_start;
    }
}

unsafe impl GlobalAlloc for BumpAllocator {
    unsafe fn alloc(&self, layout: Layout) -> *mut u8 {
        let alloc_start = align_up(self.next, layout.align());
        let alloc_end = match alloc_start.checked_add(layout.size()) {
            Some(end) => end,
            None => return ptr::null_mut(),
        };
        if alloc_end > self.heap_end {
            ptr::null_mut()
        } else {
            self.next = alloc_end;
            self.allocations += 1;
            alloc_start as *mut u8
        }
    }

    unsafe fn dealloc(&self, _ptr: *mut u8, _layout: Layout) {
        self.allocations -= 1;
        if self.allocations == 0 {
            self.next = self.heap_start;
        }
    }
}
''',
    ),
    (
        "typescript",
        "reactive_store.ts",
        '''\
type Subscriber<T> = (value: T) => void;
type Unsubscribe = () => void;

class ReactiveStore<T extends Record<string, unknown>> {
  private state: T;
  private subscribers = new Map<keyof T, Set<Subscriber<any>>>();
  private computedCache = new Map<string, { deps: (keyof T)[]; value: unknown }>();

  constructor(initialState: T) {
    this.state = new Proxy(initialState, {
      set: (target, prop, value) => {
        const key = prop as keyof T;
        const oldValue = target[key];
        target[key] = value;
        if (oldValue !== value) {
          this.notify(key);
          this.invalidateComputed(key);
        }
        return true;
      },
    });
  }

  select<K extends keyof T>(key: K): T[K] {
    return this.state[key];
  }

  subscribe<K extends keyof T>(key: K, fn: Subscriber<T[K]>): Unsubscribe {
    if (!this.subscribers.has(key)) this.subscribers.set(key, new Set());
    this.subscribers.get(key)!.add(fn);
    fn(this.state[key]);
    return () => this.subscribers.get(key)?.delete(fn);
  }

  computed<R>(name: string, deps: (keyof T)[], fn: (state: T) => R): R {
    const cached = this.computedCache.get(name);
    if (cached) return cached.value as R;
    const value = fn(this.state);
    this.computedCache.set(name, { deps, value });
    return value;
  }
}
''',
    ),
    (
        "python",
        "distributed_cache.py",
        '''\
class ConsistentHashRing:
    def __init__(self, nodes: list[str], replicas: int = 150):
        self.replicas = replicas
        self.ring: dict[int, str] = {}
        self.sorted_keys: list[int] = []
        for node in nodes:
            self.add_node(node)

    def _hash(self, key: str) -> int:
        return int(hashlib.sha256(key.encode()).hexdigest(), 16)

    def add_node(self, node: str) -> None:
        for i in range(self.replicas):
            virtual_key = self._hash(f"{node}::{i}")
            self.ring[virtual_key] = node
            self.sorted_keys.append(virtual_key)
        self.sorted_keys.sort()

    def remove_node(self, node: str) -> None:
        for i in range(self.replicas):
            virtual_key = self._hash(f"{node}::{i}")
            del self.ring[virtual_key]
            self.sorted_keys.remove(virtual_key)

    def get_node(self, key: str) -> str:
        if not self.ring:
            raise RuntimeError("Hash ring is empty")
        h = self._hash(key)
        idx = bisect.bisect_right(self.sorted_keys, h) % len(self.sorted_keys)
        return self.ring[self.sorted_keys[idx]]

    async def replicate(self, key: str, data: bytes, factor: int = 3):
        nodes = set()
        h = self._hash(key)
        idx = bisect.bisect_right(self.sorted_keys, h)
        while len(nodes) < factor:
            node = self.ring[self.sorted_keys[idx % len(self.sorted_keys)]]
            nodes.add(node)
            idx += 1
        await asyncio.gather(*[self._send(n, key, data) for n in nodes])
''',
    ),
    (
        "go",
        "scheduler.go",
        '''\
type Task struct {
    ID       string
    Priority int
    Fn       func(ctx context.Context) error
    Deadline time.Time
    Retries  int
}

type Scheduler struct {
    mu       sync.RWMutex
    queue    *PriorityQueue
    workers  int
    results  chan Result
    ctx      context.Context
    cancel   context.CancelFunc
}

func NewScheduler(workers int) *Scheduler {
    ctx, cancel := context.WithCancel(context.Background())
    s := &Scheduler{
        queue:   NewPriorityQueue(),
        workers: workers,
        results: make(chan Result, workers*2),
        ctx:     ctx,
        cancel:  cancel,
    }
    for i := 0; i < workers; i++ {
        go s.worker(i)
    }
    return s
}

func (s *Scheduler) worker(id int) {
    for {
        select {
        case <-s.ctx.Done():
            return
        default:
            task, ok := s.queue.Pop()
            if !ok {
                time.Sleep(10 * time.Millisecond)
                continue
            }
            result := s.execute(task)
            s.results <- result
        }
    }
}

func (s *Scheduler) execute(t *Task) Result {
    ctx, cancel := context.WithDeadline(s.ctx, t.Deadline)
    defer cancel()
    for attempt := 0; attempt <= t.Retries; attempt++ {
        if err := t.Fn(ctx); err == nil {
            return Result{TaskID: t.ID, Success: true}
        }
        time.Sleep(time.Duration(1<<attempt) * 100 * time.Millisecond)
    }
    return Result{TaskID: t.ID, Success: false, Error: "max retries exceeded"}
}
''',
    ),
    (
        "python",
        "transformer_block.py",
        '''\
class MultiHeadAttention(nn.Module):
    def __init__(self, d_model: int, n_heads: int, dropout: float = 0.1):
        super().__init__()
        assert d_model % n_heads == 0
        self.d_k = d_model // n_heads
        self.n_heads = n_heads
        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)
        self.W_o = nn.Linear(d_model, d_model)
        self.dropout = nn.Dropout(dropout)

    def forward(self, query, key, value, mask=None):
        batch_size = query.size(0)
        Q = self.W_q(query).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        K = self.W_k(key).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)
        V = self.W_v(value).view(batch_size, -1, self.n_heads, self.d_k).transpose(1, 2)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / math.sqrt(self.d_k)
        if mask is not None:
            scores = scores.masked_fill(mask == 0, -1e9)
        attn_weights = F.softmax(scores, dim=-1)
        attn_weights = self.dropout(attn_weights)

        context = torch.matmul(attn_weights, V)
        context = context.transpose(1, 2).contiguous().view(batch_size, -1, self.n_heads * self.d_k)
        return self.W_o(context), attn_weights
''',
    ),
    (
        "python",
        "vector_database.py",
        '''\
class HNSWIndex:
    def __init__(self, dim: int, M: int = 16, ef_construction: int = 200):
        self.dim = dim
        self.M = M
        self.ef_construction = ef_construction
        self.max_level = 0
        self.entry_point = None
        self.graphs: dict[int, dict[int, list[int]]] = {}
        self.vectors: dict[int, np.ndarray] = {}
        self._id_counter = 0

    def _distance(self, a: np.ndarray, b: np.ndarray) -> float:
        return float(1.0 - np.dot(a, b) / (np.linalg.norm(a) * np.linalg.norm(b)))

    def _random_level(self) -> int:
        ml = 1.0 / math.log(self.M)
        return int(-math.log(random.random()) * ml)

    def insert(self, vector: np.ndarray) -> int:
        node_id = self._id_counter
        self._id_counter += 1
        self.vectors[node_id] = vector / np.linalg.norm(vector)
        level = self._random_level()

        if self.entry_point is None:
            self.entry_point = node_id
            self.max_level = level
            for l in range(level + 1):
                self.graphs.setdefault(l, {})[node_id] = []
            return node_id

        current = self.entry_point
        for l in range(self.max_level, level, -1):
            current = self._greedy_search(current, vector, l)

        for l in range(min(level, self.max_level), -1, -1):
            neighbors = self._search_layer(current, vector, self.ef_construction, l)
            self.graphs.setdefault(l, {})[node_id] = neighbors[:self.M]
            for neighbor in neighbors[:self.M]:
                self.graphs[l][neighbor].append(node_id)
                if len(self.graphs[l][neighbor]) > self.M * 2:
                    self._prune(neighbor, l)
        return node_id
''',
    ),
    (
        "python",
        "compiler_ir.py",
        '''\
class IRBuilder:
    def __init__(self):
        self.blocks: list[BasicBlock] = []
        self.current_block: BasicBlock | None = None
        self.var_counter = 0
        self.label_counter = 0

    def new_block(self, name: str = "") -> BasicBlock:
        label = name or f"bb_{self.label_counter}"
        self.label_counter += 1
        block = BasicBlock(label)
        self.blocks.append(block)
        return block

    def set_block(self, block: BasicBlock):
        self.current_block = block

    def emit_add(self, left: Value, right: Value) -> Value:
        result = self._new_temp()
        self.current_block.instructions.append(
            Instruction(Op.ADD, result, [left, right])
        )
        return result

    def emit_load(self, addr: Value) -> Value:
        result = self._new_temp()
        self.current_block.instructions.append(
            Instruction(Op.LOAD, result, [addr])
        )
        return result

    def emit_store(self, addr: Value, val: Value):
        self.current_block.instructions.append(
            Instruction(Op.STORE, None, [addr, val])
        )

    def emit_branch(self, cond: Value, true_bb: BasicBlock, false_bb: BasicBlock):
        self.current_block.instructions.append(
            Instruction(Op.BR, None, [cond], targets=[true_bb, false_bb])
        )
        self.current_block.successors = [true_bb, false_bb]

    def emit_phi(self, incoming: list[tuple[Value, BasicBlock]]) -> Value:
        result = self._new_temp()
        self.current_block.instructions.append(
            Instruction(Op.PHI, result, [v for v, _ in incoming],
                        targets=[b for _, b in incoming])
        )
        return result

    def optimize(self) -> "IRBuilder":
        self._dead_code_elimination()
        self._constant_folding()
        self._common_subexpression_elimination()
        return self
''',
    ),
    (
        "python",
        "crypto_engine.py",
        '''\
class ChaCha20:
    def __init__(self, key: bytes, nonce: bytes):
        assert len(key) == 32, "Key must be 256 bits"
        assert len(nonce) == 12, "Nonce must be 96 bits"
        self.state = [0] * 16
        self.state[0:4] = [0x61707865, 0x3320646e, 0x79622d32, 0x6b206574]
        self.state[4:12] = struct.unpack("<8I", key)
        self.state[12] = 0  # counter
        self.state[13:16] = struct.unpack("<3I", nonce)

    def _quarter_round(self, a, b, c, d):
        s = self.state
        s[a] = (s[a] + s[b]) & 0xFFFFFFFF; s[d] ^= s[a]; s[d] = self._rotl(s[d], 16)
        s[c] = (s[c] + s[d]) & 0xFFFFFFFF; s[b] ^= s[c]; s[b] = self._rotl(s[b], 12)
        s[a] = (s[a] + s[b]) & 0xFFFFFFFF; s[d] ^= s[a]; s[d] = self._rotl(s[d], 8)
        s[c] = (s[c] + s[d]) & 0xFFFFFFFF; s[b] ^= s[c]; s[b] = self._rotl(s[b], 7)

    def _rotl(self, v, n):
        return ((v << n) | (v >> (32 - n))) & 0xFFFFFFFF

    def encrypt(self, plaintext: bytes) -> bytes:
        ciphertext = bytearray()
        for i in range(0, len(plaintext), 64):
            block = self._generate_block()
            chunk = plaintext[i:i+64]
            ciphertext.extend(b ^ k for b, k in zip(chunk, block))
            self.state[12] = (self.state[12] + 1) & 0xFFFFFFFF
        return bytes(ciphertext)

    def _generate_block(self) -> bytes:
        working = list(self.state)
        for _ in range(10):
            self._quarter_round(0, 4, 8, 12)
            self._quarter_round(1, 5, 9, 13)
            self._quarter_round(2, 6, 10, 14)
            self._quarter_round(3, 7, 11, 15)
            self._quarter_round(0, 5, 10, 15)
            self._quarter_round(1, 6, 11, 12)
            self._quarter_round(2, 7, 8, 13)
            self._quarter_round(3, 4, 9, 14)
        output = [(s + w) & 0xFFFFFFFF for s, w in zip(self.state, working)]
        return struct.pack("<16I", *output)
''',
    ),
    (
        "rust",
        "async_executor.rs",
        '''\
use std::collections::VecDeque;
use std::future::Future;
use std::pin::Pin;
use std::sync::{Arc, Mutex};
use std::task::{Context, Poll, RawWaker, RawWakerVTable, Waker};

type BoxFuture = Pin<Box<dyn Future<Output = ()> + Send + 'static>>;

struct Task {
    future: Mutex<BoxFuture>,
    queue: Arc<WorkStealingQueue>,
}

struct WorkStealingQueue {
    local: Mutex<VecDeque<Arc<Task>>>,
    stealable: Mutex<VecDeque<Arc<Task>>>,
}

impl WorkStealingQueue {
    fn new() -> Self {
        Self { local: Mutex::new(VecDeque::new()), stealable: Mutex::new(VecDeque::new()) }
    }

    fn push(&self, task: Arc<Task>) {
        self.local.lock().unwrap().push_back(task);
    }

    fn pop(&self) -> Option<Arc<Task>> {
        self.local.lock().unwrap().pop_front()
            .or_else(|| self.stealable.lock().unwrap().pop_front())
    }

    fn migrate_half(&self) {
        let mut local = self.local.lock().unwrap();
        let mut steal = self.stealable.lock().unwrap();
        let n = local.len() / 2;
        for _ in 0..n {
            if let Some(task) = local.pop_back() { steal.push_back(task); }
        }
    }
}

struct Executor { queue: Arc<WorkStealingQueue> }

impl Executor {
    fn new() -> Self { Self { queue: Arc::new(WorkStealingQueue::new()) } }

    fn spawn(&self, future: impl Future<Output = ()> + Send + 'static) {
        let task = Arc::new(Task {
            future: Mutex::new(Box::pin(future)),
            queue: Arc::clone(&self.queue),
        });
        self.queue.push(task);
    }

    fn block_on<F: Future>(&self, mut future: F) -> F::Output {
        let waker = noop_waker();
        let mut cx = Context::from_waker(&waker);
        let mut future = unsafe { Pin::new_unchecked(&mut future) };
        loop {
            if let Poll::Ready(val) = future.as_mut().poll(&mut cx) { return val; }
            if let Some(task) = self.queue.pop() {
                let mut fut = task.future.lock().unwrap();
                let _ = fut.as_mut().poll(&mut cx);
            }
            self.queue.migrate_half();
        }
    }
}

fn noop_waker() -> Waker {
    fn no_op(_: *const ()) {}
    fn clone(p: *const ()) -> RawWaker { RawWaker::new(p, &VTABLE) }
    static VTABLE: RawWakerVTable = RawWakerVTable::new(clone, no_op, no_op, no_op);
    unsafe { Waker::from_raw(RawWaker::new(std::ptr::null(), &VTABLE)) }
}
''',
    ),
    (
        "c",
        "ecs_world.c",
        '''\
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define MAX_ENTITIES    65536
#define MAX_COMPONENTS  64

typedef uint32_t Entity;
typedef uint32_t ComponentId;

typedef struct {
    void   *dense_data;
    Entity *dense_ids;
    int    *sparse;
    size_t  elem_size;
    int     count;
} SparseSet;

typedef struct {
    Entity    next_id;
    SparseSet components[MAX_COMPONENTS];
    int       component_count;
} World;

void world_init(World *w) {
    memset(w, 0, sizeof(World));
    w->next_id = 1;
}

Entity entity_create(World *w) { return w->next_id++; }

ComponentId component_register(World *w, size_t elem_size) {
    ComponentId id = w->component_count++;
    SparseSet *s  = &w->components[id];
    s->elem_size  = elem_size;
    s->count      = 0;
    s->dense_data = malloc(elem_size * MAX_ENTITIES);
    s->dense_ids  = malloc(sizeof(Entity) * MAX_ENTITIES);
    s->sparse     = malloc(sizeof(int) * MAX_ENTITIES);
    memset(s->sparse, -1, sizeof(int) * MAX_ENTITIES);
    return id;
}

void *component_add(World *w, Entity e, ComponentId cid) {
    SparseSet *s = &w->components[cid];
    int idx = s->count++;
    s->dense_ids[idx] = e;
    s->sparse[e] = idx;
    return (char *)s->dense_data + idx * s->elem_size;
}

void *component_get(World *w, Entity e, ComponentId cid) {
    SparseSet *s = &w->components[cid];
    int idx = s->sparse[e];
    if (idx < 0 || idx >= s->count) return NULL;
    return (char *)s->dense_data + idx * s->elem_size;
}

typedef void (*SystemFn)(World *, Entity, void **, int);

void system_run(World *w, ComponentId *required, int n_req, SystemFn fn) {
    SparseSet *primary = &w->components[required[0]];
    void *ptrs[MAX_COMPONENTS];
    for (int i = 0; i < primary->count; i++) {
        Entity e = primary->dense_ids[i];
        int valid = 1;
        for (int c = 0; c < n_req && valid; c++) {
            ptrs[c] = component_get(w, e, required[c]);
            if (!ptrs[c]) valid = 0;
        }
        if (valid) fn(w, e, ptrs, n_req);
    }
}
''',
    ),
    (
        "rust",
        "lockfree_queue.rs",
        '''\
use std::ptr;
use std::sync::atomic::{AtomicPtr, AtomicUsize, Ordering};

struct Node<T> {
    data: Option<T>,
    next: AtomicPtr<Node<T>>,
}

impl<T> Node<T> {
    fn empty() -> *mut Self {
        Box::into_raw(Box::new(Node { data: None, next: AtomicPtr::new(ptr::null_mut()) }))
    }

    fn with_data(val: T) -> *mut Self {
        Box::into_raw(Box::new(Node { data: Some(val), next: AtomicPtr::new(ptr::null_mut()) }))
    }
}

pub struct MpscQueue<T> {
    head: AtomicPtr<Node<T>>,
    tail: AtomicPtr<Node<T>>,
    len:  AtomicUsize,
}

unsafe impl<T: Send> Send for MpscQueue<T> {}
unsafe impl<T: Send> Sync for MpscQueue<T> {}

impl<T> MpscQueue<T> {
    pub fn new() -> Self {
        let sentinel = Node::<T>::empty();
        MpscQueue {
            head: AtomicPtr::new(sentinel),
            tail: AtomicPtr::new(sentinel),
            len:  AtomicUsize::new(0),
        }
    }

    pub fn enqueue(&self, val: T) {
        let new_node = Node::with_data(val);
        loop {
            let tail = self.tail.load(Ordering::Acquire);
            let next = unsafe { &(*tail).next };
            let next_ptr = next.load(Ordering::Acquire);
            if next_ptr.is_null() {
                if next.compare_exchange(
                    ptr::null_mut(), new_node, Ordering::AcqRel, Ordering::Acquire,
                ).is_ok() {
                    let _ = self.tail.compare_exchange(
                        tail, new_node, Ordering::AcqRel, Ordering::Relaxed,
                    );
                    self.len.fetch_add(1, Ordering::Relaxed);
                    return;
                }
            } else {
                let _ = self.tail.compare_exchange(
                    tail, next_ptr, Ordering::AcqRel, Ordering::Relaxed,
                );
            }
        }
    }

    pub fn dequeue(&self) -> Option<T> {
        loop {
            let head = self.head.load(Ordering::Acquire);
            let next = unsafe { (*head).next.load(Ordering::Acquire) };
            if next.is_null() { return None; }
            if self.head.compare_exchange(
                head, next, Ordering::AcqRel, Ordering::Acquire,
            ).is_ok() {
                let val = unsafe { (*next).data.take() };
                unsafe { drop(Box::from_raw(head)); }
                self.len.fetch_sub(1, Ordering::Relaxed);
                return val;
            }
        }
    }

    pub fn len(&self) -> usize { self.len.load(Ordering::Relaxed) }
    pub fn is_empty(&self) -> bool { self.len() == 0 }
}

impl<T> Drop for MpscQueue<T> {
    fn drop(&mut self) {
        while self.dequeue().is_some() {}
        unsafe { drop(Box::from_raw(self.head.load(Ordering::Relaxed))); }
    }
}
''',
    ),
    (
        "go",
        "raft_consensus.go",
        '''\
package raft

import (
	"math/rand"
	"sync"
	"time"
)

type State int

const (
	Follower State = iota
	Candidate
	Leader
)

type LogEntry struct {
	Term    uint64
	Index   uint64
	Command []byte
}

type RaftNode struct {
	mu          sync.RWMutex
	id          string
	currentTerm uint64
	votedFor    string
	log         []LogEntry
	commitIndex uint64
	lastApplied uint64
	state       State
	peers       []string
	nextIndex   map[string]uint64
	matchIndex  map[string]uint64
	heartbeatCh chan struct{}
}

type AppendEntriesReq struct {
	Term         uint64
	LeaderID     string
	PrevLogIndex uint64
	PrevLogTerm  uint64
	Entries      []LogEntry
	LeaderCommit uint64
}

func (n *RaftNode) startElection() {
	n.mu.Lock()
	n.state = Candidate
	n.currentTerm++
	n.votedFor = n.id
	term := n.currentTerm
	lastIdx := uint64(len(n.log) - 1)
	lastTerm := n.log[lastIdx].Term
	n.mu.Unlock()

	votes := 1
	for _, peer := range n.peers {
		go func(p string) {
			resp := n.sendRequestVote(p, term, lastIdx, lastTerm)
			n.mu.Lock()
			defer n.mu.Unlock()
			if resp.VoteGranted && n.state == Candidate {
				votes++
				if votes > (len(n.peers)+1)/2 {
					n.state = Leader
					for _, pr := range n.peers {
						n.nextIndex[pr] = uint64(len(n.log))
						n.matchIndex[pr] = 0
					}
					go n.sendHeartbeats()
				}
			}
		}(peer)
	}
}

func (n *RaftNode) runElectionTimer() {
	timeout := time.Duration(150+rand.Intn(150)) * time.Millisecond
	timer := time.NewTimer(timeout)
	defer timer.Stop()
	select {
	case <-timer.C:
		n.startElection()
	case <-n.heartbeatCh:
		return
	}
}
''',
    ),
    (
        "go",
        "wal_engine.go",
        '''\
package storage

import (
	"encoding/binary"
	"hash/crc32"
	"io"
	"os"
	"path/filepath"
	"sort"
	"fmt"
)

const (
	segmentMaxBytes = 64 * 1024 * 1024
	recordHeaderLen = 4 + 4 + 8
)

type WAL struct {
	dir         string
	active      *os.File
	activeSize  int64
	nextSeq     uint64
	segments    []string
}

type Record struct {
	Seq  uint64
	Data []byte
}

func OpenWAL(dir string) (*WAL, error) {
	if err := os.MkdirAll(dir, 0750); err != nil {
		return nil, fmt.Errorf("wal: mkdir %s: %w", dir, err)
	}
	w := &WAL{dir: dir}
	if err := w.discoverSegments(); err != nil {
		return nil, err
	}
	return w, w.rotateSegment()
}

func (w *WAL) Append(data []byte) (uint64, error) {
	seq := w.nextSeq
	w.nextSeq++
	buf := make([]byte, recordHeaderLen+len(data))
	binary.BigEndian.PutUint32(buf[4:8], uint32(len(data)))
	binary.BigEndian.PutUint64(buf[8:16], seq)
	copy(buf[recordHeaderLen:], data)
	binary.BigEndian.PutUint32(buf[0:4], crc32.ChecksumIEEE(buf[4:]))
	if _, err := w.active.Write(buf); err != nil {
		return 0, fmt.Errorf("wal: write record: %w", err)
	}
	if err := w.active.Sync(); err != nil {
		return 0, fmt.Errorf("wal: fsync: %w", err)
	}
	w.activeSize += int64(len(buf))
	if w.activeSize >= segmentMaxBytes {
		return seq, w.rotateSegment()
	}
	return seq, nil
}

func (w *WAL) Recover(fromSeq uint64) ([]Record, error) {
	var records []Record
	for _, seg := range w.segments {
		f, err := os.Open(seg)
		if err != nil {
			return nil, err
		}
		for {
			hdr := make([]byte, recordHeaderLen)
			if _, err := io.ReadFull(f, hdr); err != nil {
				break
			}
			length := binary.BigEndian.Uint32(hdr[4:8])
			seq := binary.BigEndian.Uint64(hdr[8:16])
			payload := make([]byte, length)
			if _, err := io.ReadFull(f, payload); err != nil {
				break
			}
			storedCRC := binary.BigEndian.Uint32(hdr[0:4])
			if crc32.ChecksumIEEE(append(hdr[4:], payload...)) != storedCRC {
				break
			}
			if seq >= fromSeq {
				records = append(records, Record{Seq: seq, Data: payload})
			}
		}
		f.Close()
	}
	return records, nil
}

func (w *WAL) discoverSegments() error {
	matches, _ := filepath.Glob(filepath.Join(w.dir, "seg-*"))
	sort.Strings(matches)
	w.segments = matches
	return nil
}
''',
    ),
    (
        "go",
        "gossip_protocol.go",
        '''\
package membership

import (
	"math/rand"
	"net"
	"sync"
	"time"
	"encoding/json"
)

type NodeState int

const (
	Alive NodeState = iota
	Suspected
	Dead
)

type Member struct {
	Addr        net.IP
	Port        uint16
	State       NodeState
	Incarnation uint64
	LastSeen    time.Time
}

type GossipNode struct {
	mu           sync.RWMutex
	self         Member
	members      map[string]*Member
	suspectTimer map[string]*time.Timer
	fanout       int
	interval     time.Duration
	suspicionMs  time.Duration
	eventCh      chan MemberEvent
}

type MemberEvent struct {
	Type   string
	Member Member
}

func NewGossipNode(bindAddr string, port uint16) *GossipNode {
	return &GossipNode{
		self:         Member{Addr: net.ParseIP(bindAddr), Port: port, State: Alive},
		members:      make(map[string]*Member),
		suspectTimer: make(map[string]*time.Timer),
		fanout:       3,
		interval:     200 * time.Millisecond,
		suspicionMs:  2 * time.Second,
		eventCh:      make(chan MemberEvent, 256),
	}
}

func (g *GossipNode) protocolLoop() {
	ticker := time.NewTicker(g.interval)
	defer ticker.Stop()
	for range ticker.C {
		g.mu.RLock()
		targets := g.selectRandomPeers(g.fanout)
		g.mu.RUnlock()
		for _, t := range targets {
			go g.sendPing(t)
		}
	}
}

func (g *GossipNode) selectRandomPeers(n int) []*Member {
	alive := make([]*Member, 0, len(g.members))
	for _, m := range g.members {
		if m.State != Dead {
			alive = append(alive, m)
		}
	}
	rand.Shuffle(len(alive), func(i, j int) { alive[i], alive[j] = alive[j], alive[i] })
	if n > len(alive) {
		n = len(alive)
	}
	return alive[:n]
}

func (g *GossipNode) mergeMemberState(remote []Member) {
	g.mu.Lock()
	defer g.mu.Unlock()
	for _, rm := range remote {
		key := rm.Addr.String()
		existing, ok := g.members[key]
		if !ok {
			g.members[key] = &rm
			g.eventCh <- MemberEvent{Type: "join", Member: rm}
			continue
		}
		if rm.Incarnation > existing.Incarnation {
			existing.Incarnation = rm.Incarnation
			existing.State = rm.State
			existing.LastSeen = time.Now()
		}
	}
}

func (g *GossipNode) sendPing(target *Member) {
	msg := gossipMessage{Sender: g.self.Addr.String()}
	g.mu.RLock()
	for _, m := range g.members {
		msg.Members = append(msg.Members, *m)
	}
	g.mu.RUnlock()
	payload, _ := json.Marshal(msg)
	conn, err := net.DialUDP("udp", nil, &net.UDPAddr{IP: target.Addr, Port: int(target.Port)})
	if err != nil {
		g.handleSuspect(target.Addr.String())
		return
	}
	defer conn.Close()
	conn.Write(payload)
}
''',
    ),
    (
        "java",
        "EventStore.java",
        '''\
public class EventStore {
    private final ConcurrentHashMap<String, List<VersionedEvent>> streams = new ConcurrentHashMap<>();
    private final ConcurrentHashMap<String, Snapshot> snapshots = new ConcurrentHashMap<>();
    private final ReadWriteLock lock = new ReentrantReadWriteLock();

    public void append(String streamId, List<Event> events, long expectedVersion) {
        lock.writeLock().lock();
        try {
            List<VersionedEvent> stream = streams.computeIfAbsent(streamId, k -> new ArrayList<>());
            long currentVersion = stream.isEmpty() ? 0 : stream.get(stream.size() - 1).version();
            if (currentVersion != expectedVersion) {
                throw new OptimisticConcurrencyException(
                    "Stream " + streamId + " at version " + currentVersion + ", expected " + expectedVersion);
            }
            long version = expectedVersion;
            for (Event event : events) {
                stream.add(new VersionedEvent(++version, event, Instant.now()));
            }
        } finally { lock.writeLock().unlock(); }
    }

    public EventStream loadStream(String streamId, long afterVersion) {
        lock.readLock().lock();
        try {
            Snapshot snap = snapshots.get(streamId);
            long fromVersion = (snap != null && snap.version() >= afterVersion) ? snap.version() : afterVersion;
            List<VersionedEvent> stream = streams.getOrDefault(streamId, List.of());
            List<VersionedEvent> slice = stream.stream()
                .filter(e -> e.version() > fromVersion).collect(Collectors.toList());
            return new EventStream(streamId, snap, slice);
        } finally { lock.readLock().unlock(); }
    }

    public void saveSnapshot(String streamId, Object state, long version) {
        snapshots.put(streamId, new Snapshot(state, version, Instant.now()));
    }

    record VersionedEvent(long version, Event event, Instant timestamp) {}
    record Snapshot(Object state, long version, Instant createdAt) {}
    record EventStream(String id, Snapshot snapshot, List<VersionedEvent> events) {}
}
''',
    ),
    (
        "kotlin",
        "ActorSystem.kt",
        '''\
class ActorSystem(private val scope: CoroutineScope = CoroutineScope(Dispatchers.Default)) {
    private val registry = ConcurrentHashMap<String, ActorRef>()

    fun <T> actorOf(name: String, supervisor: SupervisorStrategy = SupervisorStrategy.Restart,
                    handler: suspend ActorContext.(T) -> Unit): ActorRef {
        val mailbox = Channel<Any>(capacity = Channel.BUFFERED)
        val ctx = ActorContext(name, this)
        val job = scope.launch {
            var restarts = 0
            while (isActive) {
                try {
                    for (msg in mailbox) {
                        @Suppress("UNCHECKED_CAST")
                        handler(ctx, msg as T)
                    }
                } catch (e: Exception) {
                    when (supervisor) {
                        SupervisorStrategy.Restart -> { if (++restarts > 3) { mailbox.close(); break } }
                        SupervisorStrategy.Stop -> { mailbox.close(); break }
                        SupervisorStrategy.Resume -> continue
                    }
                }
            }
            registry.remove(name)
        }
        val ref = ActorRef(name, mailbox, job)
        registry[name] = ref
        return ref
    }

    fun lookup(name: String): ActorRef? = registry[name]
    fun shutdown() { scope.cancel(); registry.clear() }

    class ActorRef(val name: String, private val channel: Channel<Any>, private val job: Job) {
        suspend fun send(msg: Any) = channel.send(msg)
        fun close() { channel.close(); job.cancel() }
    }

    class ActorContext(val self: String, val system: ActorSystem)
    enum class SupervisorStrategy { Restart, Stop, Resume }
}
''',
    ),
    (
        "java",
        "CircuitBreaker.java",
        '''\
public class CircuitBreaker {
    enum State { CLOSED, OPEN, HALF_OPEN }
    private volatile State state = State.CLOSED;
    private final AtomicInteger failureCount = new AtomicInteger(0);
    private final int failureThreshold;
    private final long resetTimeoutMs;
    private volatile long lastFailureTime;
    private final int halfOpenMaxAttempts;
    private final AtomicInteger halfOpenAttempts = new AtomicInteger(0);

    public CircuitBreaker(int failureThreshold, long resetTimeoutMs, int halfOpenMaxAttempts) {
        this.failureThreshold = failureThreshold;
        this.resetTimeoutMs = resetTimeoutMs;
        this.halfOpenMaxAttempts = halfOpenMaxAttempts;
    }

    public <T> T execute(Supplier<T> action) throws CircuitOpenException {
        if (state == State.OPEN) {
            if (System.currentTimeMillis() - lastFailureTime >= resetTimeoutMs) {
                transitionTo(State.HALF_OPEN);
            } else {
                throw new CircuitOpenException("Circuit is OPEN, retry after timeout");
            }
        }
        try {
            T result = action.get();
            onSuccess();
            return result;
        } catch (Exception e) {
            onFailure();
            throw e;
        }
    }

    private synchronized void onSuccess() {
        if (state == State.HALF_OPEN && halfOpenAttempts.incrementAndGet() >= halfOpenMaxAttempts) {
            transitionTo(State.CLOSED);
        }
        failureCount.set(0);
    }

    private synchronized void onFailure() {
        lastFailureTime = System.currentTimeMillis();
        if (failureCount.incrementAndGet() >= failureThreshold) {
            transitionTo(State.OPEN);
        }
    }

    private void transitionTo(State newState) {
        state = newState;
        failureCount.set(0);
        halfOpenAttempts.set(0);
    }

    public State getState() { return state; }
}
''',
    ),
    (
        "typescript",
        "vdom_diff.ts",
        '''\
type VNode = {
  tag: string;
  props: Record<string, any>;
  children: (VNode | string)[];
  key?: string;
};

type Patch =
  | { type: "INSERT"; node: VNode; index: number }
  | { type: "REMOVE"; index: number }
  | { type: "REPLACE"; oldNode: VNode; newNode: VNode }
  | { type: "UPDATE_PROPS"; removed: string[]; set: Record<string, any> }
  | { type: "REORDER"; moves: { from: number; to: number }[] };

function diffProps(a: VNode, b: VNode): Patch | null {
  const removed = Object.keys(a.props).filter((k) => !(k in b.props));
  const set: Record<string, any> = {};
  for (const [k, v] of Object.entries(b.props)) {
    if (JSON.stringify(a.props[k]) !== JSON.stringify(v)) set[k] = v;
  }
  if (!removed.length && !Object.keys(set).length) return null;
  return { type: "UPDATE_PROPS", removed, set };
}

function diff(oldTree: VNode, newTree: VNode): Patch[] {
  if (oldTree.tag !== newTree.tag) {
    return [{ type: "REPLACE", oldNode: oldTree, newNode: newTree }];
  }
  const patches: Patch[] = [];
  const propPatch = diffProps(oldTree, newTree);
  if (propPatch) patches.push(propPatch);

  const keyedOld = new Map(
    oldTree.children.filter((c): c is VNode => typeof c !== "string")
      .map((c, i) => [c.key ?? `__idx_${i}`, { node: c, index: i }])
  );
  const moves: { from: number; to: number }[] = [];
  newTree.children.forEach((child, i) => {
    if (typeof child === "string") return;
    const key = child.key ?? `__idx_${i}`;
    const prev = keyedOld.get(key);
    if (!prev) patches.push({ type: "INSERT", node: child, index: i });
    else if (prev.index !== i) moves.push({ from: prev.index, to: i });
  });
  if (moves.length) patches.push({ type: "REORDER", moves });
  return patches;
}
''',
    ),
    (
        "typescript",
        "query_builder.ts",
        '''\
type Table = Record<string, unknown>;

interface QueryState<T extends Table> {
  table: string;
  columns: (keyof T)[];
  wheres: string[];
  joins: string[];
  orderBys: string[];
  limitVal?: number;
}

class QueryBuilder<T extends Table> {
  private state: QueryState<T>;

  constructor(table: string) {
    this.state = { table, columns: [], wheres: [], joins: [], orderBys: [] };
  }

  select<K extends keyof T>(...cols: K[]): QueryBuilder<Pick<T, K>> {
    const next = this.clone<Pick<T, K>>();
    next.state.columns = cols as any;
    return next;
  }

  where<K extends keyof T>(
    col: K, op: "=" | "!=" | ">" | "<" | "LIKE", val: T[K]
  ): this {
    const escaped = typeof val === "string" ? `'${val}'` : String(val);
    this.state.wheres.push(`${String(col)} ${op} ${escaped}`);
    return this;
  }

  join<U extends Table>(
    table: string, on: `${string}.${string} = ${string}.${string}`
  ): QueryBuilder<T & U> {
    const next = this.clone<T & U>();
    next.state.joins.push(`JOIN ${table} ON ${on}`);
    return next;
  }

  orderBy(col: keyof T, dir: "ASC" | "DESC" = "ASC"): this {
    this.state.orderBys.push(`${String(col)} ${dir}`);
    return this;
  }

  limit(n: number): this { this.state.limitVal = n; return this; }

  toSQL(): string {
    const cols = this.state.columns.length
      ? this.state.columns.join(", ") : "*";
    let sql = `SELECT ${cols} FROM ${this.state.table}`;
    if (this.state.joins.length) sql += ` ${this.state.joins.join(" ")}`;
    if (this.state.wheres.length)
      sql += ` WHERE ${this.state.wheres.join(" AND ")}`;
    if (this.state.orderBys.length)
      sql += ` ORDER BY ${this.state.orderBys.join(", ")}`;
    if (this.state.limitVal !== undefined) sql += ` LIMIT ${this.state.limitVal}`;
    return sql;
  }

  private clone<U extends Table>(): QueryBuilder<U> {
    const qb = new QueryBuilder<U>(this.state.table);
    qb.state = JSON.parse(JSON.stringify(this.state));
    return qb;
  }
}
''',
    ),
    (
        "typescript",
        "middleware_engine.ts",
        '''\
interface Context {
  req: { method: string; path: string; headers: Record<string, string> };
  res: { status: number; body: unknown; headers: Record<string, string> };
  state: Map<string, unknown>;
}

type NextFn = () => Promise<void>;
type Middleware = (ctx: Context, next: NextFn) => Promise<void>;
type ErrorMiddleware = (
  err: Error, ctx: Context, next: NextFn
) => Promise<void>;

class MiddlewareEngine {
  private stack: Middleware[] = [];
  private errorHandlers: ErrorMiddleware[] = [];

  use(fn: Middleware): this { this.stack.push(fn); return this; }

  onError(fn: ErrorMiddleware): this {
    this.errorHandlers.push(fn);
    return this;
  }

  async handle(ctx: Context): Promise<Context> {
    let index = 0;
    const dispatch = async (): Promise<void> => {
      if (index >= this.stack.length) return;
      const mw = this.stack[index++];
      try {
        await mw(ctx, dispatch);
      } catch (err) {
        await this.runErrorHandlers(err as Error, ctx);
      }
    };
    await dispatch();
    return ctx;
  }

  private async runErrorHandlers(err: Error, ctx: Context): Promise<void> {
    for (const handler of this.errorHandlers) {
      try {
        await handler(err, ctx, async () => {});
        return;
      } catch (next) {
        err = next as Error;
      }
    }
    ctx.res.status = 500;
    ctx.res.body = { error: err.message };
  }

  static createContext(method: string, path: string): Context {
    return {
      req: { method, path, headers: {} },
      res: { status: 200, body: null, headers: {} },
      state: new Map(),
    };
  }
}
''',
    ),
    (
        "haskell",
        "Parser.hs",
        '''\
module Parser where

import Control.Applicative (Alternative(..))
import Data.Char (isDigit, isAlpha)

newtype Parser a = Parser { runParser :: String -> [(a, String)] }

instance Functor Parser where
  fmap f (Parser p) = Parser $ \\s -> [(f x, rest) | (x, rest) <- p s]

instance Applicative Parser where
  pure x = Parser $ \\s -> [(x, s)]
  (Parser pf) <*> (Parser pa) = Parser $ \\s ->
    [(f a, rest') | (f, rest) <- pf s, (a, rest') <- pa rest]

instance Monad Parser where
  return = pure
  (Parser p) >>= f = Parser $ \\s ->
    concatMap (\\(a, rest) -> runParser (f a) rest) (p s)

instance Alternative Parser where
  empty = Parser $ const []
  (Parser p) <|> (Parser q) = Parser $ \\s ->
    case p s of { [] -> q s; res -> res }

satisfy :: (Char -> Bool) -> Parser Char
satisfy pred = Parser $ \\case
  (c:cs) | pred c -> [(c, cs)]
  _               -> []

char :: Char -> Parser Char
char c = satisfy (== c)

many1 :: Parser a -> Parser [a]
many1 p = (:) <$> p <*> many p

sepBy :: Parser a -> Parser sep -> Parser [a]
sepBy p sep = ((:) <$> p <*> many (sep *> p)) <|> pure []

chainl1 :: Parser a -> Parser (a -> a -> a) -> Parser a
chainl1 p op = do
  x <- p
  rest x where rest a = (do f <- op; b <- p; rest (f a b)) <|> pure a

between :: Parser a -> Parser b -> Parser c -> Parser c
between open close p = open *> p <* close
''',
    ),
    (
        "elixir",
        "supervisor_tree.ex",
        '''\
defmodule ClusterSupervisor do
  use GenServer
  require Logger

  @heartbeat_interval 5_000
  @max_restarts 3
  @restart_window_ms 60_000

  defstruct children: %{}, restart_history: [], strategy: :one_for_one

  def start_link(opts \\\\ []) do
    GenServer.start_link(__MODULE__, opts, name: __MODULE__)
  end

  def init(opts) do
    strategy = Keyword.get(opts, :strategy, :one_for_one)
    Process.send_after(self(), :heartbeat, @heartbeat_interval)
    {:ok, %__MODULE__{strategy: strategy}}
  end

  def start_child(child_spec) do
    GenServer.call(__MODULE__, {:start_child, child_spec})
  end

  def handle_call({:start_child, spec}, _from, state) do
    case do_start_child(spec) do
      {:ok, pid} ->
        ref = Process.monitor(pid)
        entry = %{spec: spec, pid: pid, ref: ref, restarts: 0}
        {:reply, {:ok, pid}, put_in(state.children[ref], entry)}
      error -> {:reply, error, state}
    end
  end

  def handle_info({:DOWN, ref, :process, _pid, reason}, state) do
    {child, children} = Map.pop(state.children, ref)
    Logger.warn("Child #{inspect(child.spec.id)} exited: #{inspect(reason)}")
    state = apply_strategy(%{state | children: children}, child, reason)
    {:noreply, state}
  end

  def handle_info(:heartbeat, state) do
    Enum.each(state.children, fn {_ref, child} ->
      send(child.pid, {:health_check, self()})
    end)
    Process.send_after(self(), :heartbeat, @heartbeat_interval)
    {:noreply, prune_restart_history(state)}
  end
''',
    ),
    (
        "zig",
        "memory_pool.zig",
        '''\
const std = @import("std");

pub fn MemoryPool(comptime T: type, comptime pool_size: usize) type {
    return struct {
        const Self = @This();
        const aligned_size = std.mem.alignForward(usize, @sizeOf(T), @alignOf(T));

        const Node = struct { next: ?*Node };

        buffer: [pool_size * aligned_size]u8 align(@alignOf(T)) = undefined,
        free_list: ?*Node = null,
        allocated_count: usize = 0,

        pub fn init(self: *Self) void {
            self.free_list = null;
            self.allocated_count = 0;
            var i: usize = pool_size;
            while (i > 0) {
                i -= 1;
                const ptr = self.slotPtr(i);
                const node: *Node = @ptrCast(@alignCast(ptr));
                node.next = self.free_list;
                self.free_list = node;
            }
        }

        fn slotPtr(self: *Self, index: usize) [*]u8 {
            return @as([*]u8, &self.buffer) + index * aligned_size;
        }

        pub fn alloc(self: *Self) ?*T {
            const node = self.free_list orelse return null;
            self.free_list = node.next;
            self.allocated_count += 1;
            const ptr: *T = @ptrCast(@alignCast(node));
            ptr.* = std.mem.zeroes(T);
            return ptr;
        }

        pub fn free(self: *Self, ptr: *T) void {
            const node: *Node = @ptrCast(@alignCast(ptr));
            node.next = self.free_list;
            self.free_list = node;
            self.allocated_count -= 1;
        }

        pub fn usage(self: *const Self) f64 {
            return @as(f64, @floatFromInt(self.allocated_count)) /
                   @as(f64, @floatFromInt(pool_size));
        }
    };
}
''',
    ),
    (
        "python",
        "ray_tracer.py",
        '''\
import numpy as np
from dataclasses import dataclass, field
from typing import Optional, List, Tuple

@dataclass
class Ray:
    origin: np.ndarray
    direction: np.ndarray
    depth: int = 0
    def at(self, t: float) -> np.ndarray:
        return self.origin + t * self.direction

@dataclass
class Hit:
    t: float
    point: np.ndarray
    normal: np.ndarray
    material: dict = field(default_factory=dict)

class BVHNode:
    def __init__(self, primitives: List, axis: int = 0):
        primitives.sort(key=lambda p: p.centroid[axis])
        if len(primitives) <= 2:
            self.left = primitives[0]
            self.right = primitives[-1]
        else:
            mid = len(primitives) // 2
            self.left = BVHNode(primitives[:mid], (axis + 1) % 3)
            self.right = BVHNode(primitives[mid:], (axis + 1) % 3)
        self.bbox = self._merge_bounds(self.left, self.right)

    def _merge_bounds(self, a, b) -> Tuple[np.ndarray, np.ndarray]:
        return (np.minimum(a.bbox[0], b.bbox[0]), np.maximum(a.bbox[1], b.bbox[1]))

    def trace(self, ray: Ray, t_min=1e-4, t_max=1e12) -> Optional[Hit]:
        if not self._intersect_bbox(ray, t_min, t_max):
            return None
        hit_l = self.left.trace(ray, t_min, t_max) if hasattr(self.left, "trace") else self.left.intersect(ray, t_min, t_max)
        nearest = hit_l.t if hit_l else t_max
        hit_r = self.right.trace(ray, t_min, nearest) if hasattr(self.right, "trace") else self.right.intersect(ray, t_min, nearest)
        return hit_r or hit_l

    def _intersect_bbox(self, ray: Ray, t_min: float, t_max: float) -> bool:
        inv_d = 1.0 / (ray.direction + 1e-30)
        t0 = (self.bbox[0] - ray.origin) * inv_d
        t1 = (self.bbox[1] - ray.origin) * inv_d
        tmin = np.max(np.minimum(t0, t1).clip(min=t_min))
        tmax = np.min(np.maximum(t0, t1).clip(max=t_max))
        return tmax >= tmin
''',
    ),
    (
        "python",
        "rl_agent.py",
        '''\
import torch
import torch.nn as nn
import numpy as np
from torch.distributions import Categorical

class ActorCritic(nn.Module):
    def __init__(self, obs_dim: int, act_dim: int, hidden: int = 128):
        super().__init__()
        self.shared = nn.Sequential(nn.Linear(obs_dim, hidden), nn.Tanh(), nn.Linear(hidden, hidden), nn.Tanh())
        self.policy_head = nn.Linear(hidden, act_dim)
        self.value_head = nn.Linear(hidden, 1)

    def forward(self, x):
        h = self.shared(x)
        return Categorical(logits=self.policy_head(h)), self.value_head(h).squeeze(-1)

class TrajectoryBuffer:
    def __init__(self):
        self.obs, self.acts, self.rews, self.vals, self.logp = [], [], [], [], []
    def store(self, o, a, r, v, lp):
        self.obs.append(o); self.acts.append(a); self.rews.append(r); self.vals.append(v); self.logp.append(lp)
    def compute_gae(self, last_val: float, gamma=0.99, lam=0.95) -> tuple:
        vals = np.array(self.vals + [last_val])
        rews = np.array(self.rews)
        deltas = rews + gamma * vals[1:] - vals[:-1]
        advantages = np.zeros_like(rews)
        gae = 0.0
        for t in reversed(range(len(rews))):
            gae = deltas[t] + gamma * lam * gae
            advantages[t] = gae
        returns = advantages + np.array(self.vals)
        return (advantages - advantages.mean()) / (advantages.std() + 1e-8), returns

class PPOAgent:
    def __init__(self, obs_dim: int, act_dim: int, lr=3e-4, clip_eps=0.2, epochs=10):
        self.net = ActorCritic(obs_dim, act_dim)
        self.optimizer = torch.optim.Adam(self.net.parameters(), lr=lr)
        self.clip_eps, self.epochs = clip_eps, epochs
        self.buffer = TrajectoryBuffer()

    def update(self):
        adv, ret = self.buffer.compute_gae(last_val=0.0)
        obs_t = torch.tensor(np.array(self.buffer.obs), dtype=torch.float32)
        act_t = torch.tensor(self.buffer.acts); old_logp = torch.tensor(self.buffer.logp)
        adv_t = torch.tensor(adv, dtype=torch.float32); ret_t = torch.tensor(ret, dtype=torch.float32)
        for _ in range(self.epochs):
            dist, vals = self.net(obs_t)
            ratio = (dist.log_prob(act_t) - old_logp).exp()
            clipped = torch.clamp(ratio, 1 - self.clip_eps, 1 + self.clip_eps) * adv_t
            policy_loss = -torch.min(ratio * adv_t, clipped).mean()
            value_loss = (ret_t - vals).pow(2).mean()
            self.optimizer.zero_grad()
            (policy_loss + 0.5 * value_loss - 0.01 * dist.entropy().mean()).backward()
            nn.utils.clip_grad_norm_(self.net.parameters(), 0.5)
            self.optimizer.step()
        self.buffer = TrajectoryBuffer()
''',
    ),
    (
        "python",
        "graph_engine.py",
        '''\
from dataclasses import dataclass, field
from typing import Dict, Set, List, Optional, Callable, Iterator
from collections import defaultdict

@dataclass(frozen=True)
class Triple:
    subject: str
    predicate: str
    object: str

class TripleStore:
    def __init__(self):
        self._spo: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))
        self._pos: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))
        self._osp: Dict[str, Dict[str, Set[str]]] = defaultdict(lambda: defaultdict(set))

    def add(self, t: Triple):
        self._spo[t.subject][t.predicate].add(t.object)
        self._pos[t.predicate][t.object].add(t.subject)
        self._osp[t.object][t.subject].add(t.predicate)

    def match(self, s=None, p=None, o=None) -> Iterator[Triple]:
        if s and p:
            for obj in self._spo.get(s, {}).get(p, []):
                if o is None or obj == o: yield Triple(s, p, obj)
        elif p and o:
            for sub in self._pos.get(p, {}).get(o, []):
                if s is None or sub == s: yield Triple(sub, p, o)
        else:
            for sub, preds in self._spo.items():
                if s and sub != s: continue
                for pred, objs in preds.items():
                    if p and pred != p: continue
                    for obj in objs:
                        if o and obj != o: continue
                        yield Triple(sub, pred, obj)

class GraphEngine:
    def __init__(self):
        self.store = TripleStore()
        self.rules: List[Callable[[TripleStore], List[Triple]]] = []

    def add_rule(self, fn: Callable):
        self.rules.append(fn)

    def materialize(self, max_rounds: int = 10) -> int:
        total = 0
        for _ in range(max_rounds):
            inferred = [t for rule in self.rules for t in rule(self.store)]
            new = [t for t in inferred if not list(self.store.match(t.subject, t.predicate, t.object))]
            if not new: break
            for t in new: self.store.add(t)
            total += len(new)
        return total

    def query(self, patterns: List[tuple], bindings=None) -> List[dict]:
        bindings = bindings or {}
        if not patterns: return [bindings]
        (s, p, o), rest = patterns[0], patterns[1:]
        s_val = bindings.get(s) if s.startswith("?") else s
        p_val = bindings.get(p) if p.startswith("?") else p
        o_val = bindings.get(o) if o.startswith("?") else o
        results = []
        for triple in self.store.match(s_val, p_val, o_val):
            b = {**bindings}
            for var, val in [(s, triple.subject), (p, triple.predicate), (o, triple.object)]:
                if var.startswith("?"): b[var] = val
            results.extend(self.query(rest, b))
        return results
''',
    ),
    (
        "cpp",
        "btree_index.cpp",
        '''\
template <typename K, typename V, int ORDER = 64>
class BPlusTree {
    struct Node {
        bool is_leaf;
        int count;
        K keys[ORDER - 1];
        union {
            Node* children[ORDER];
            V     values[ORDER - 1];
        };
        Node* next;  // leaf chain

        Node(bool leaf) : is_leaf(leaf), count(0), next(nullptr) {
            memset(children, 0, sizeof(children));
        }
    };

    Node* root_;
    int   height_;
    int   size_;

public:
    BPlusTree() : root_(new Node(true)), height_(0), size_(0) {}

    V* search(const K& key) const {
        Node* node = root_;
        for (int h = height_; h > 0; --h) {
            int i = std::upper_bound(node->keys, node->keys + node->count, key) - node->keys;
            node = node->children[i];
        }
        int i = std::lower_bound(node->keys, node->keys + node->count, key) - node->keys;
        return (i < node->count && node->keys[i] == key) ? &node->values[i] : nullptr;
    }

    void insert(const K& key, const V& value) {
        Node* overflow = insert_recursive(root_, key, value, height_);
        if (overflow) {
            Node* new_root = new Node(false);
            new_root->keys[0] = overflow->keys[0];
            new_root->children[0] = root_;
            new_root->children[1] = overflow;
            new_root->count = 1;
            root_ = new_root;
            ++height_;
        }
        ++size_;
    }

private:
    Node* insert_recursive(Node* node, const K& key, const V& val, int depth) {
        int i = std::upper_bound(node->keys, node->keys + node->count, key) - node->keys;
        if (depth == 0) {
            std::memmove(&node->keys[i + 1], &node->keys[i], (node->count - i) * sizeof(K));
            std::memmove(&node->values[i + 1], &node->values[i], (node->count - i) * sizeof(V));
            node->keys[i] = key;
            node->values[i] = val;
            ++node->count;
        } else {
            Node* overflow = insert_recursive(node->children[i], key, val, depth - 1);
            if (!overflow) return nullptr;
            std::memmove(&node->keys[i + 1], &node->keys[i], (node->count - i) * sizeof(K));
            node->keys[i] = overflow->keys[0];
            ++node->count;
        }
        return (node->count >= ORDER - 1) ? split(node) : nullptr;
    }

    Node* split(Node* node) {
        int mid = node->count / 2;
        Node* sibling = new Node(node->is_leaf);
        sibling->count = node->count - mid;
        std::memcpy(sibling->keys, &node->keys[mid], sibling->count * sizeof(K));
        if (node->is_leaf) {
            std::memcpy(sibling->values, &node->values[mid], sibling->count * sizeof(V));
            sibling->next = node->next;
            node->next = sibling;
        }
        node->count = mid;
        return sibling;
    }
};
''',
    ),
    (
        "swift",
        "actor_runtime.swift",
        '''\
import Foundation

actor TaskPool {
    private var pending: [CheckedContinuation<Void, Never>] = []
    private var available: Int

    init(maxConcurrency: Int) {
        self.available = maxConcurrency
    }

    func acquire() async {
        if available > 0 {
            available -= 1
        } else {
            await withCheckedContinuation { continuation in
                pending.append(continuation)
            }
        }
    }

    func release() {
        if let next = pending.first {
            pending.removeFirst()
            next.resume()
        } else {
            available += 1
        }
    }
}

actor EventBus {
    typealias Handler = @Sendable (any Sendable) async -> Void
    private var subscribers: [String: [UUID: Handler]] = [:]

    func subscribe(_ event: String, handler: @escaping Handler) -> UUID {
        let id = UUID()
        subscribers[event, default: [:]][id] = handler
        return id
    }

    func unsubscribe(_ event: String, id: UUID) {
        subscribers[event]?[id] = nil
    }

    func emit(_ event: String, payload: any Sendable) async {
        guard let handlers = subscribers[event] else { return }
        await withTaskGroup(of: Void.self) { group in
            for (_, handler) in handlers {
                group.addTask { await handler(payload) }
            }
        }
    }
}

struct Pipeline<Input: Sendable, Output: Sendable>: Sendable {
    private let transform: @Sendable (Input) async throws -> Output

    init(_ transform: @escaping @Sendable (Input) async throws -> Output) {
        self.transform = transform
    }

    func then<Next: Sendable>(
        _ next: @escaping @Sendable (Output) async throws -> Next
    ) -> Pipeline<Input, Next> {
        Pipeline<Input, Next> { input in
            try await next(self.transform(input))
        }
    }

    func execute(_ input: Input) async throws -> Output {
        try await transform(input)
    }
}
''',
    ),
    (
        "python",
        "crdt_engine.py",
        '''\
from dataclasses import dataclass, field
from typing import Dict, Set, Tuple, Any
import time
import uuid

@dataclass
class VectorClock:
    counters: Dict[str, int] = field(default_factory=dict)

    def increment(self, node_id: str):
        self.counters[node_id] = self.counters.get(node_id, 0) + 1

    def merge(self, other: "VectorClock"):
        for k, v in other.counters.items():
            self.counters[k] = max(self.counters.get(k, 0), v)

    def __ge__(self, other: "VectorClock") -> bool:
        return all(self.counters.get(k, 0) >= v for k, v in other.counters.items())

class LWWRegister:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.value: Any = None
        self.timestamp: float = 0.0

    def set(self, value: Any):
        self.value = value
        self.timestamp = time.monotonic()

    def merge(self, other: "LWWRegister"):
        if other.timestamp > self.timestamp:
            self.value = other.value
            self.timestamp = other.timestamp

class ORSet:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.elements: Dict[Any, Set[str]] = {}
        self.tombstones: Dict[Any, Set[str]] = {}

    def add(self, element: Any):
        tag = f"{self.node_id}:{uuid.uuid4().hex[:8]}"
        self.elements.setdefault(element, set()).add(tag)

    def remove(self, element: Any):
        if element in self.elements:
            self.tombstones.setdefault(element, set()).update(self.elements[element])
            del self.elements[element]

    def merge(self, other: "ORSet"):
        for elem, tags in other.elements.items():
            existing = self.elements.setdefault(elem, set())
            existing.update(tags - self.tombstones.get(elem, set()))
        for elem, tags in other.tombstones.items():
            self.tombstones.setdefault(elem, set()).update(tags)
            if elem in self.elements:
                self.elements[elem] -= tags
                if not self.elements[elem]:
                    del self.elements[elem]

    def lookup(self) -> Set[Any]:
        return set(self.elements.keys())

class CRDTDocument:
    def __init__(self, node_id: str):
        self.node_id = node_id
        self.clock = VectorClock()
        self.registers: Dict[str, LWWRegister] = {}
        self.sets: Dict[str, ORSet] = {}

    def set_field(self, key: str, value: Any):
        self.clock.increment(self.node_id)
        reg = self.registers.setdefault(key, LWWRegister(self.node_id))
        reg.set(value)

    def merge(self, other: "CRDTDocument"):
        self.clock.merge(other.clock)
        for key, reg in other.registers.items():
            self.registers.setdefault(key, LWWRegister(self.node_id)).merge(reg)
        for key, orset in other.sets.items():
            self.sets.setdefault(key, ORSet(self.node_id)).merge(orset)
''',
    ),
    (
        "rust",
        "lsm_storage.rs",
        '''\
use std::collections::BTreeMap;
use std::fs::{self, File};
use std::io::{BufWriter, Write, BufRead, BufReader};
use std::path::{Path, PathBuf};
use std::sync::{Arc, Mutex, RwLock};

struct MemTable {
    entries: BTreeMap<Vec<u8>, Option<Vec<u8>>>,
    size_bytes: usize,
}

impl MemTable {
    fn new() -> Self { Self { entries: BTreeMap::new(), size_bytes: 0 } }

    fn put(&mut self, key: Vec<u8>, value: Vec<u8>) {
        self.size_bytes += key.len() + value.len();
        self.entries.insert(key, Some(value));
    }

    fn delete(&mut self, key: Vec<u8>) {
        self.size_bytes += key.len();
        self.entries.insert(key, None);
    }

    fn get(&self, key: &[u8]) -> Option<Option<&Vec<u8>>> {
        self.entries.get(key).map(|v| v.as_ref())
    }
}

struct SSTable {
    path: PathBuf,
    index: BTreeMap<Vec<u8>, u64>,
    bloom_filter: BloomFilter,
    level: u32,
}

impl SSTable {
    fn write_from_memtable(dir: &Path, table: &MemTable, seq: u64, level: u32) -> Self {
        let path = dir.join(format!("L{}-{:08}.sst", level, seq));
        let file = BufWriter::new(File::create(&path).unwrap());
        let mut index = BTreeMap::new();
        let mut bloom = BloomFilter::with_capacity(table.entries.len());
        let mut offset = 0u64;
        for (key, value) in &table.entries {
            bloom.insert(key);
            index.insert(key.clone(), offset);
            let record_len = Self::encode_record(key, value.as_ref(), &file);
            offset += record_len as u64;
        }
        Self { path, index, bloom_filter: bloom, level }
    }

    fn get(&self, key: &[u8]) -> Option<Option<Vec<u8>>> {
        if !self.bloom_filter.might_contain(key) { return None; }
        self.index.get(key).and_then(|&offset| self.read_at(offset))
    }
}

pub struct LSMTree {
    memtable: Arc<RwLock<MemTable>>,
    immutable: Arc<Mutex<Vec<MemTable>>>,
    levels: Arc<RwLock<Vec<Vec<SSTable>>>>,
    dir: PathBuf,
    max_memtable_size: usize,
    sequence: Arc<Mutex<u64>>,
}

impl LSMTree {
    pub fn open(dir: impl AsRef<Path>) -> Self {
        let dir = dir.as_ref().to_path_buf();
        fs::create_dir_all(&dir).unwrap();
        Self {
            memtable: Arc::new(RwLock::new(MemTable::new())),
            immutable: Arc::new(Mutex::new(Vec::new())),
            levels: Arc::new(RwLock::new(vec![Vec::new(); 7])),
            dir,
            max_memtable_size: 4 * 1024 * 1024,
            sequence: Arc::new(Mutex::new(0)),
        }
    }

    pub fn get(&self, key: &[u8]) -> Option<Vec<u8>> {
        if let Some(entry) = self.memtable.read().unwrap().get(key) {
            return entry.cloned();
        }
        for imm in self.immutable.lock().unwrap().iter().rev() {
            if let Some(entry) = imm.get(key) { return entry.cloned(); }
        }
        let levels = self.levels.read().unwrap();
        for level in &*levels {
            for sst in level.iter().rev() {
                if let Some(entry) = sst.get(key) { return entry; }
            }
        }
        None
    }
}
''',
    ),
    (
        "scala",
        "effect_system.scala",
        '''\
sealed trait IO[+A] {
  def flatMap[B](f: A => IO[B]): IO[B] = IO.FlatMap(this, f)
  def map[B](f: A => B): IO[B] = flatMap(a => IO.Pure(f(a)))
  def *>[B](that: IO[B]): IO[B] = flatMap(_ => that)
  def handleError[B >: A](f: Throwable => IO[B]): IO[B] = IO.HandleError(this, f)
  def unsafeRun(): A = IO.run(this)
}

object IO {
  case class Pure[A](value: A) extends IO[A]
  case class Suspend[A](thunk: () => A) extends IO[A]
  case class FlatMap[A, B](source: IO[A], f: A => IO[B]) extends IO[B]
  case class HandleError[A](source: IO[A], handler: Throwable => IO[A]) extends IO[A]
  case class Async[A](register: (Either[Throwable, A] => Unit) => Unit) extends IO[A]

  def pure[A](a: A): IO[A] = Pure(a)
  def suspend[A](thunk: => A): IO[A] = Suspend(() => thunk)
  def async[A](register: (Either[Throwable, A] => Unit) => Unit): IO[A] = Async(register)

  def run[A](io: IO[A]): A = {
    var current: IO[Any] = io
    var stack: List[Any => IO[Any]] = Nil
    var errorHandlers: List[Throwable => IO[Any]] = Nil

    while (true) {
      current match {
        case Pure(value) =>
          stack match {
            case Nil => return value.asInstanceOf[A]
            case f :: rest => stack = rest; current = f(value)
          }
        case Suspend(thunk) =>
          try { current = Pure(thunk()) }
          catch { case e: Throwable => current = handleErr(e, errorHandlers) }
        case FlatMap(source, f) =>
          stack = f.asInstanceOf[Any => IO[Any]] :: stack
          current = source
        case HandleError(source, handler) =>
          errorHandlers = handler.asInstanceOf[Throwable => IO[Any]] :: errorHandlers
          current = source
        case Async(register) =>
          var result: Either[Throwable, Any] = null
          register(r => result = r)
          result match {
            case Right(value) => current = Pure(value)
            case Left(error) => current = handleErr(error, errorHandlers)
          }
      }
    }
    throw new IllegalStateException("unreachable")
  }

  private def handleErr(e: Throwable, handlers: List[Throwable => IO[Any]]): IO[Any] =
    handlers match {
      case Nil => throw e
      case h :: _ => h(e)
    }

  def traverse[A, B](as: List[A])(f: A => IO[B]): IO[List[B]] =
    as.foldRight(pure(List.empty[B])) { (a, acc) =>
      f(a).flatMap(b => acc.map(bs => b :: bs))
    }

  def parTraverse[A, B](as: List[A])(f: A => IO[B]): IO[List[B]] = {
    val futures = as.map(a => async[B] { cb =>
      scala.concurrent.Future(run(f(a)))(scala.concurrent.ExecutionContext.global)
        .onComplete(t => cb(t.toEither))(scala.concurrent.ExecutionContext.global)
    })
    traverse(futures)(identity)
  }
}
''',
    ),
    (
        "cpp",
        "fiber_scheduler.cpp",
        '''\
#include <ucontext.h>
#include <functional>
#include <queue>
#include <vector>
#include <memory>
#include <cstdint>

constexpr size_t STACK_SIZE = 64 * 1024;

class Fiber {
public:
    enum class State { Ready, Running, Suspended, Finished };

    uint64_t          id;
    State             state = State::Ready;
    ucontext_t        ctx{};
    std::vector<char> stack;
    std::function<void()> fn;

    explicit Fiber(uint64_t id, std::function<void()> f)
        : id(id), stack(STACK_SIZE), fn(std::move(f)) {
        getcontext(&ctx);
        ctx.uc_stack.ss_sp   = stack.data();
        ctx.uc_stack.ss_size = STACK_SIZE;
        ctx.uc_link          = nullptr;
    }
};

class FiberScheduler {
    ucontext_t main_ctx_{};
    std::queue<std::shared_ptr<Fiber>> run_queue_;
    std::shared_ptr<Fiber> current_;
    uint64_t next_id_ = 0;
    bool     running_ = false;

    static FiberScheduler* instance_;
    static void fiber_entry() {
        auto& sched = *instance_;
        sched.current_->fn();
        sched.current_->state = Fiber::State::Finished;
        swapcontext(&sched.current_->ctx, &sched.main_ctx_);
    }

public:
    FiberScheduler() { instance_ = this; }

    uint64_t spawn(std::function<void()> fn) {
        auto fiber = std::make_shared<Fiber>(next_id_++, std::move(fn));
        makecontext(&fiber->ctx, fiber_entry, 0);
        run_queue_.push(fiber);
        return fiber->id;
    }

    void yield() {
        if (!current_) return;
        current_->state = Fiber::State::Suspended;
        run_queue_.push(current_);
        swapcontext(&current_->ctx, &main_ctx_);
    }

    void run() {
        running_ = true;
        while (!run_queue_.empty()) {
            current_ = run_queue_.front();
            run_queue_.pop();
            if (current_->state == Fiber::State::Finished) continue;
            current_->state = Fiber::State::Running;
            swapcontext(&main_ctx_, &current_->ctx);
        }
        running_ = false;
        current_.reset();
    }

    size_t pending() const { return run_queue_.size(); }
};

FiberScheduler* FiberScheduler::instance_ = nullptr;
''',
    ),
    (
        "ocaml",
        "type_checker.ml",
        '''\
type ty =
  | TInt
  | TBool
  | TArrow of ty * ty
  | TVar of tvar ref
  | TForall of string * ty
and tvar =
  | Unbound of string * int
  | Link of ty

type expr =
  | EInt of int
  | EBool of bool
  | EVar of string
  | ELam of string * expr
  | EApp of expr * expr
  | ELet of string * expr * expr
  | EIf of expr * expr * expr

type env = (string * ty) list

let gensym =
  let counter = ref 0 in
  fun () -> incr counter; Printf.sprintf "_t%d" !counter

let new_tvar level = TVar (ref (Unbound (gensym (), level)))

let rec occurs_check id level = function
  | TVar { contents = Link t } -> occurs_check id level t
  | TVar ({ contents = Unbound (id', level') } as tv) ->
    if id = id' then failwith "infinite type"
    else if level' > level then tv := Unbound (id', level)
  | TArrow (a, b) -> occurs_check id level a; occurs_check id level b
  | _ -> ()

let rec unify t1 t2 =
  if t1 == t2 then ()
  else match t1, t2 with
  | TVar { contents = Link t }, t' | t', TVar { contents = Link t } ->
    unify t t'
  | TVar ({ contents = Unbound (id, level) } as tv), t
  | t, TVar ({ contents = Unbound (id, level) } as tv) ->
    occurs_check id level t;
    tv := Link t
  | TArrow (a1, b1), TArrow (a2, b2) ->
    unify a1 a2; unify b1 b2
  | TInt, TInt | TBool, TBool -> ()
  | _ -> failwith "type mismatch"

let rec infer env level = function
  | EInt _ -> TInt
  | EBool _ -> TBool
  | EVar x -> (try List.assoc x env with Not_found -> failwith ("unbound: " ^ x))
  | ELam (x, body) ->
    let tv = new_tvar level in
    let body_ty = infer ((x, tv) :: env) level body in
    TArrow (tv, body_ty)
  | EApp (fn, arg) ->
    let fn_ty = infer env level fn in
    let arg_ty = infer env level arg in
    let ret_ty = new_tvar level in
    unify fn_ty (TArrow (arg_ty, ret_ty));
    ret_ty
  | ELet (x, e, body) ->
    let e_ty = infer env (level + 1) e in
    let gen_ty = generalize level e_ty in
    infer ((x, gen_ty) :: env) level body
  | EIf (cond, then_, else_) ->
    unify (infer env level cond) TBool;
    let t = infer env level then_ in
    unify t (infer env level else_);
    t

and generalize level ty =
  match ty with
  | TVar { contents = Unbound (id, l) } when l > level -> TForall (id, ty)
  | TArrow (a, b) -> TArrow (generalize level a, generalize level b)
  | _ -> ty
''',
    ),
    (
        "python",
        "garbage_collector.py",
        '''\
from enum import Enum, auto
from typing import Optional
from collections import deque

class Color(Enum):
    WHITE = auto()
    GRAY = auto()
    BLACK = auto()

class GCObject:
    __slots__ = ("value", "color", "references", "size_bytes", "generation")

    def __init__(self, value, size_bytes: int = 64):
        self.value = value
        self.color = Color.WHITE
        self.references: list["GCObject"] = []
        self.size_bytes = size_bytes
        self.generation = 0

class TriColorCollector:
    def __init__(self, heap_limit: int = 1024 * 1024):
        self.heap: list[GCObject] = []
        self.roots: list[GCObject] = []
        self.heap_limit = heap_limit
        self.bytes_allocated = 0
        self.collections = 0
        self.total_freed = 0
        self.gen_thresholds = [700, 10, 10]
        self.gen_counts = [0, 0, 0]

    def allocate(self, value, size_bytes: int = 64) -> GCObject:
        if self.bytes_allocated + size_bytes > self.heap_limit:
            self.collect()
        obj = GCObject(value, size_bytes)
        self.heap.append(obj)
        self.bytes_allocated += size_bytes
        self.gen_counts[0] += 1
        return obj

    def add_reference(self, parent: GCObject, child: GCObject):
        parent.references.append(child)
        if parent.color == Color.BLACK:
            parent.color = Color.GRAY

    def collect(self, target_gen: Optional[int] = None) -> int:
        self.collections += 1
        gen = target_gen if target_gen is not None else self._select_generation()
        self._mark_phase(gen)
        freed = self._sweep_phase(gen)
        self._promote_survivors(gen)
        self.total_freed += freed
        return freed

    def _select_generation(self) -> int:
        for g in range(len(self.gen_thresholds)):
            if self.gen_counts[g] >= self.gen_thresholds[g]:
                return g
        return 0

    def _mark_phase(self, target_gen: int):
        for obj in self.heap:
            obj.color = Color.WHITE
        worklist: deque[GCObject] = deque()
        for root in self.roots:
            root.color = Color.GRAY
            worklist.append(root)
        while worklist:
            obj = worklist.popleft()
            obj.color = Color.BLACK
            for ref in obj.references:
                if ref.color == Color.WHITE:
                    ref.color = Color.GRAY
                    worklist.append(ref)

    def _sweep_phase(self, target_gen: int) -> int:
        freed = 0
        survivors = []
        for obj in self.heap:
            if obj.color == Color.WHITE and obj.generation <= target_gen:
                freed += obj.size_bytes
                self.bytes_allocated -= obj.size_bytes
            else:
                survivors.append(obj)
        self.heap = survivors
        return freed

    def _promote_survivors(self, gen: int):
        max_gen = len(self.gen_thresholds) - 1
        for obj in self.heap:
            if obj.generation == gen and obj.generation < max_gen:
                obj.generation += 1
        self.gen_counts[gen] = 0
''',
    ),
    (
        "go",
        "tcp_proxy.go",
        '''\
package proxy

import (
	"context"
	"io"
	"log"
	"net"
	"sync"
	"sync/atomic"
	"time"
)

type LoadBalancer struct {
	backends    []string
	index       uint64
	healthCheck sync.Map
}

func (lb *LoadBalancer) Next() string {
	n := atomic.AddUint64(&lb.index, 1)
	for i := 0; i < len(lb.backends); i++ {
		idx := (int(n) + i) % len(lb.backends)
		addr := lb.backends[idx]
		if healthy, ok := lb.healthCheck.Load(addr); ok && healthy.(bool) {
			return addr
		}
	}
	return lb.backends[int(n)%len(lb.backends)]
}

type TCPProxy struct {
	listenAddr  string
	lb          *LoadBalancer
	connPool    sync.Pool
	activeConns int64
	listener    net.Listener
}

func NewTCPProxy(listen string, backends []string) *TCPProxy {
	lb := &LoadBalancer{backends: backends}
	for _, b := range backends {
		lb.healthCheck.Store(b, true)
	}
	return &TCPProxy{
		listenAddr: listen,
		lb:         lb,
		connPool:   sync.Pool{New: func() interface{} { return make([]byte, 32*1024) }},
	}
}

func (p *TCPProxy) Serve(ctx context.Context) error {
	var err error
	p.listener, err = net.Listen("tcp", p.listenAddr)
	if err != nil {
		return err
	}
	go p.healthLoop(ctx)
	for {
		conn, err := p.listener.Accept()
		if err != nil {
			select {
			case <-ctx.Done():
				return nil
			default:
				log.Printf("accept error: %v", err)
				continue
			}
		}
		go p.handleConn(ctx, conn)
	}
}

func (p *TCPProxy) handleConn(ctx context.Context, client net.Conn) {
	atomic.AddInt64(&p.activeConns, 1)
	defer atomic.AddInt64(&p.activeConns, -1)
	defer client.Close()

	backend := p.lb.Next()
	upstream, err := net.DialTimeout("tcp", backend, 3*time.Second)
	if err != nil {
		p.lb.healthCheck.Store(backend, false)
		return
	}
	defer upstream.Close()

	done := make(chan struct{})
	go func() {
		buf := p.connPool.Get().([]byte)
		io.CopyBuffer(upstream, client, buf)
		p.connPool.Put(buf)
		close(done)
	}()

	buf := p.connPool.Get().([]byte)
	io.CopyBuffer(client, upstream, buf)
	p.connPool.Put(buf)
	<-done
}

func (p *TCPProxy) healthLoop(ctx context.Context) {
	ticker := time.NewTicker(5 * time.Second)
	defer ticker.Stop()
	for {
		select {
		case <-ctx.Done():
			return
		case <-ticker.C:
			for _, addr := range p.lb.backends {
				conn, err := net.DialTimeout("tcp", addr, 2*time.Second)
				p.lb.healthCheck.Store(addr, err == nil)
				if err == nil { conn.Close() }
			}
		}
	}
}
''',
    ),
    (
        "rust",
        "ecs_archetype.rs",
        '''\
use std::any::{Any, TypeId};
use std::collections::HashMap;
use std::sync::atomic::{AtomicU64, Ordering};

type Entity = u64;
static NEXT_ENTITY: AtomicU64 = AtomicU64::new(1);

struct ComponentStorage {
    data: Vec<Box<dyn Any>>,
    entity_to_index: HashMap<Entity, usize>,
    index_to_entity: Vec<Entity>,
}

impl ComponentStorage {
    fn new() -> Self {
        Self { data: Vec::new(), entity_to_index: HashMap::new(), index_to_entity: Vec::new() }
    }

    fn insert(&mut self, entity: Entity, component: Box<dyn Any>) {
        let index = self.data.len();
        self.data.push(component);
        self.entity_to_index.insert(entity, index);
        self.index_to_entity.push(entity);
    }

    fn get<T: 'static>(&self, entity: Entity) -> Option<&T> {
        let &index = self.entity_to_index.get(&entity)?;
        self.data[index].downcast_ref::<T>()
    }

    fn get_mut<T: 'static>(&mut self, entity: Entity) -> Option<&mut T> {
        let &index = self.entity_to_index.get(&entity)?;
        self.data[index].downcast_mut::<T>()
    }

    fn remove(&mut self, entity: Entity) -> Option<Box<dyn Any>> {
        let index = *self.entity_to_index.get(&entity)?;
        let last = self.data.len() - 1;
        self.data.swap(index, last);
        self.index_to_entity.swap(index, last);
        if index < last {
            let moved = self.index_to_entity[index];
            self.entity_to_index.insert(moved, index);
        }
        self.entity_to_index.remove(&entity);
        self.index_to_entity.pop();
        Some(self.data.pop().unwrap())
    }
}

pub struct World {
    storages: HashMap<TypeId, ComponentStorage>,
    entities: HashMap<Entity, Vec<TypeId>>,
}

impl World {
    pub fn new() -> Self {
        Self { storages: HashMap::new(), entities: HashMap::new() }
    }

    pub fn spawn(&mut self) -> Entity {
        let id = NEXT_ENTITY.fetch_add(1, Ordering::Relaxed);
        self.entities.insert(id, Vec::new());
        id
    }

    pub fn insert<T: Any + 'static>(&mut self, entity: Entity, component: T) {
        let type_id = TypeId::of::<T>();
        let storage = self.storages.entry(type_id).or_insert_with(ComponentStorage::new);
        storage.insert(entity, Box::new(component));
        if let Some(types) = self.entities.get_mut(&entity) {
            if !types.contains(&type_id) { types.push(type_id); }
        }
    }

    pub fn query<T: Any + 'static>(&self) -> impl Iterator<Item = (Entity, &T)> {
        let type_id = TypeId::of::<T>();
        self.storages.get(&type_id).into_iter().flat_map(|storage| {
            storage.index_to_entity.iter().filter_map(move |&entity| {
                storage.get::<T>(entity).map(|comp| (entity, comp))
            })
        })
    }

    pub fn despawn(&mut self, entity: Entity) {
        if let Some(types) = self.entities.remove(&entity) {
            for type_id in types {
                if let Some(storage) = self.storages.get_mut(&type_id) {
                    storage.remove(entity);
                }
            }
        }
    }
}
''',
    ),
    (
        "typescript",
        "signal_runtime.ts",
        '''\
let currentObserver: Computation | null = null;
let batchDepth = 0;
const pendingEffects = new Set<Computation>();

class Signal<T> {
  private value: T;
  private subscribers = new Set<Computation>();

  constructor(initialValue: T) {
    this.value = initialValue;
  }

  get(): T {
    if (currentObserver) {
      this.subscribers.add(currentObserver);
      currentObserver.dependencies.add(this);
    }
    return this.value;
  }

  set(newValue: T | ((prev: T) => T)): void {
    const resolved = typeof newValue === "function"
      ? (newValue as (prev: T) => T)(this.value) : newValue;
    if (Object.is(this.value, resolved)) return;
    this.value = resolved;
    for (const sub of this.subscribers) {
      sub.stale = true;
      if (batchDepth > 0) pendingEffects.add(sub);
      else sub.execute();
    }
  }

  unsubscribe(comp: Computation): void {
    this.subscribers.delete(comp);
  }
}

class Computation {
  dependencies = new Set<Signal<any>>();
  stale = true;
  private fn: () => void;
  private cleanupFn: (() => void) | null = null;

  constructor(fn: () => void) {
    this.fn = fn;
    this.execute();
  }

  execute(): void {
    this.cleanup();
    for (const dep of this.dependencies) dep.unsubscribe(this);
    this.dependencies.clear();
    const prev = currentObserver;
    currentObserver = this;
    try { this.fn(); }
    finally { currentObserver = prev; this.stale = false; }
  }

  onCleanup(fn: () => void): void { this.cleanupFn = fn; }
  cleanup(): void {
    if (this.cleanupFn) { this.cleanupFn(); this.cleanupFn = null; }
  }

  dispose(): void {
    this.cleanup();
    for (const dep of this.dependencies) dep.unsubscribe(this);
    this.dependencies.clear();
  }
}

function createSignal<T>(value: T): [() => T, (v: T | ((p: T) => T)) => void] {
  const signal = new Signal(value);
  return [() => signal.get(), (v) => signal.set(v)];
}

function createEffect(fn: () => void): () => void {
  const comp = new Computation(fn);
  return () => comp.dispose();
}

function createMemo<T>(fn: () => T): () => T {
  const [get, set] = createSignal<T>(undefined as T);
  createEffect(() => set(fn()));
  return get;
}

function batch(fn: () => void): void {
  batchDepth++;
  try { fn(); }
  finally {
    batchDepth--;
    if (batchDepth === 0) {
      for (const effect of pendingEffects) effect.execute();
      pendingEffects.clear();
    }
  }
}
''',
    ),
    (
        "python",
        "bloom_filter.py",
        '''\
import math
import mmh3
from bitarray import bitarray

class ScalableBloomFilter:
    class Slice:
        def __init__(self, capacity: int, error_rate: float):
            self.size = self._optimal_size(capacity, error_rate)
            self.hash_count = self._optimal_hashes(self.size, capacity)
            self.bits = bitarray(self.size)
            self.bits.setall(0)
            self.count = 0
            self.capacity = capacity

        @staticmethod
        def _optimal_size(n: int, p: float) -> int:
            return int(-n * math.log(p) / (math.log(2) ** 2))

        @staticmethod
        def _optimal_hashes(m: int, n: int) -> int:
            return max(1, int(m / n * math.log(2)))

        def _get_positions(self, item: bytes) -> list[int]:
            h1 = mmh3.hash(item, 0, signed=False)
            h2 = mmh3.hash(item, h1, signed=False)
            return [(h1 + i * h2) % self.size for i in range(self.hash_count)]

        def add(self, item: bytes) -> bool:
            positions = self._get_positions(item)
            was_present = all(self.bits[p] for p in positions)
            for p in positions:
                self.bits[p] = 1
            if not was_present:
                self.count += 1
            return not was_present

        def __contains__(self, item: bytes) -> bool:
            return all(self.bits[p] for p in self._get_positions(item))

        @property
        def is_full(self) -> bool:
            return self.count >= self.capacity

    def __init__(self, initial_capacity: int = 1000, error_rate: float = 0.01,
                 growth_factor: int = 2, tightening_ratio: float = 0.9):
        self.error_rate = error_rate
        self.growth_factor = growth_factor
        self.tightening_ratio = tightening_ratio
        self.slices: list[ScalableBloomFilter.Slice] = [
            self.Slice(initial_capacity, error_rate)
        ]

    def add(self, item: str) -> bool:
        data = item.encode("utf-8")
        if data in self:
            return False
        active = self.slices[-1]
        if active.is_full:
            new_cap = active.capacity * self.growth_factor
            new_err = self.error_rate * (self.tightening_ratio ** len(self.slices))
            active = self.Slice(new_cap, new_err)
            self.slices.append(active)
        return active.add(data)

    def __contains__(self, item) -> bool:
        data = item.encode("utf-8") if isinstance(item, str) else item
        return any(data in s for s in self.slices)

    @property
    def count(self) -> int:
        return sum(s.count for s in self.slices)

    @property
    def false_positive_rate(self) -> float:
        return 1.0 - math.prod(
            1.0 - (1.0 - math.exp(-s.hash_count * s.count / s.size)) ** s.hash_count
            for s in self.slices
        )
''',
    ),
    (
        "c",
        "coroutine_runtime.c",
        '''\
#include <setjmp.h>
#include <stdint.h>
#include <stdlib.h>
#include <string.h>

#define CO_STACK_SIZE  (32 * 1024)
#define CO_MAX_TASKS   256

typedef enum { CO_DEAD, CO_READY, CO_RUNNING, CO_SUSPENDED } co_state_t;
typedef void (*co_func_t)(void *arg);

typedef struct {
    jmp_buf     ctx;
    uint8_t    *stack;
    co_state_t  state;
    co_func_t   func;
    void       *arg;
    int         id;
} co_task_t;

typedef struct {
    co_task_t  tasks[CO_MAX_TASKS];
    int        current;
    int        count;
    jmp_buf    scheduler_ctx;
} co_scheduler_t;

static co_scheduler_t g_sched;

static void co_trampoline(void) {
    co_task_t *task = &g_sched.tasks[g_sched.current];
    task->func(task->arg);
    task->state = CO_DEAD;
    longjmp(g_sched.scheduler_ctx, 1);
}

int co_create(co_func_t func, void *arg) {
    if (g_sched.count >= CO_MAX_TASKS) return -1;
    int id = g_sched.count++;
    co_task_t *task = &g_sched.tasks[id];
    task->id     = id;
    task->func   = func;
    task->arg    = arg;
    task->state  = CO_READY;
    task->stack  = (uint8_t *)malloc(CO_STACK_SIZE);
    return id;
}

void co_yield(void) {
    co_task_t *task = &g_sched.tasks[g_sched.current];
    task->state = CO_SUSPENDED;
    if (setjmp(task->ctx) == 0) {
        longjmp(g_sched.scheduler_ctx, 1);
    }
}

void co_resume(int id) {
    if (id < 0 || id >= g_sched.count) return;
    co_task_t *task = &g_sched.tasks[id];
    if (task->state == CO_DEAD) return;
    g_sched.current = id;
    task->state = CO_RUNNING;
    if (setjmp(g_sched.scheduler_ctx) == 0) {
        if (task->state == CO_READY) {
            uintptr_t sp = (uintptr_t)(task->stack + CO_STACK_SIZE);
            sp &= ~(uintptr_t)0xF;
            __asm__ volatile(
                "mov %0, %%rsp\\n"
                "call *%1\\n"
                :: "r"(sp), "r"(co_trampoline)
            );
        } else {
            longjmp(task->ctx, 1);
        }
    }
}

void co_run_all(void) {
    int alive;
    do {
        alive = 0;
        for (int i = 0; i < g_sched.count; i++) {
            if (g_sched.tasks[i].state != CO_DEAD) {
                alive++;
                co_resume(i);
            }
        }
    } while (alive > 0);
}

void co_destroy(int id) {
    if (id >= 0 && id < g_sched.count) {
        free(g_sched.tasks[id].stack);
        g_sched.tasks[id].state = CO_DEAD;
    }
}
''',
    ),
    (
        "python",
        "distributed_lock.py",
        '''\
import asyncio
import hashlib
import time
import random
from dataclasses import dataclass
from typing import Optional

@dataclass
class LockInfo:
    resource: str
    token: str
    ttl_ms: int
    acquired_at: float
    owner: str

class RedlockAlgorithm:
    def __init__(self, nodes: list[str], quorum: Optional[int] = None):
        self.nodes = nodes
        self.quorum = quorum or (len(nodes) // 2 + 1)
        self.clock_drift_factor = 0.01
        self.retry_count = 3
        self.retry_delay_ms = 200

    def _generate_token(self) -> str:
        entropy = f"{time.monotonic()}-{random.getrandbits(128)}"
        return hashlib.sha256(entropy.encode()).hexdigest()[:32]

    async def acquire(self, resource: str, ttl_ms: int = 10000) -> Optional[LockInfo]:
        token = self._generate_token()
        for attempt in range(self.retry_count):
            start = time.monotonic() * 1000
            successes = await self._try_lock_all(resource, token, ttl_ms)
            elapsed = time.monotonic() * 1000 - start
            drift = ttl_ms * self.clock_drift_factor + 2
            validity = ttl_ms - elapsed - drift

            if successes >= self.quorum and validity > 0:
                return LockInfo(
                    resource=resource, token=token, ttl_ms=int(validity),
                    acquired_at=time.monotonic(), owner=self.nodes[0],
                )
            await self._unlock_all(resource, token)
            jitter = random.uniform(0, self.retry_delay_ms)
            await asyncio.sleep((self.retry_delay_ms + jitter) / 1000)
        return None

    async def release(self, lock: LockInfo) -> int:
        return await self._unlock_all(lock.resource, lock.token)

    async def extend(self, lock: LockInfo, ttl_ms: int) -> Optional[LockInfo]:
        successes = await self._try_lock_all(lock.resource, lock.token, ttl_ms)
        if successes >= self.quorum:
            return LockInfo(
                resource=lock.resource, token=lock.token,
                ttl_ms=ttl_ms, acquired_at=time.monotonic(), owner=lock.owner,
            )
        return None

    async def _try_lock_all(self, resource: str, token: str, ttl_ms: int) -> int:
        tasks = [self._try_lock_node(node, resource, token, ttl_ms) for node in self.nodes]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return sum(1 for r in results if r is True)

    async def _try_lock_node(self, node: str, resource: str, token: str, ttl_ms: int) -> bool:
        try:
            return await asyncio.wait_for(
                self._set_if_not_exists(node, resource, token, ttl_ms),
                timeout=ttl_ms / 1000 * 0.1,
            )
        except (asyncio.TimeoutError, ConnectionError):
            return False

    async def _unlock_all(self, resource: str, token: str) -> int:
        tasks = [self._release_node(node, resource, token) for node in self.nodes]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        return sum(1 for r in results if r is True)
''',
    ),
    (
        "go",
        "skiplist.go",
        '''\
package skiplist

import (
	"math"
	"math/rand"
	"sync"
)

const maxLevel = 32
const probability = 0.25

type node[K comparable, V any] struct {
	key     K
	value   V
	forward []*node[K, V]
}

type SkipList[K comparable, V any] struct {
	mu     sync.RWMutex
	head   *node[K, V]
	level  int
	length int
	less   func(a, b K) bool
}

func New[K comparable, V any](less func(a, b K) bool) *SkipList[K, V] {
	head := &node[K, V]{forward: make([]*node[K, V], maxLevel)}
	return &SkipList[K, V]{head: head, level: 1, less: less}
}

func (sl *SkipList[K, V]) randomLevel() int {
	lvl := 1
	for lvl < maxLevel && rand.Float64() < probability {
		lvl++
	}
	return lvl
}

func (sl *SkipList[K, V]) Insert(key K, value V) {
	sl.mu.Lock()
	defer sl.mu.Unlock()

	update := make([]*node[K, V], maxLevel)
	current := sl.head

	for i := sl.level - 1; i >= 0; i-- {
		for current.forward[i] != nil && sl.less(current.forward[i].key, key) {
			current = current.forward[i]
		}
		update[i] = current
	}

	if fwd := current.forward[0]; fwd != nil && !sl.less(fwd.key, key) && !sl.less(key, fwd.key) {
		fwd.value = value
		return
	}

	lvl := sl.randomLevel()
	if lvl > sl.level {
		for i := sl.level; i < lvl; i++ {
			update[i] = sl.head
		}
		sl.level = lvl
	}

	newNode := &node[K, V]{key: key, value: value, forward: make([]*node[K, V], lvl)}
	for i := 0; i < lvl; i++ {
		newNode.forward[i] = update[i].forward[i]
		update[i].forward[i] = newNode
	}
	sl.length++
}

func (sl *SkipList[K, V]) Search(key K) (V, bool) {
	sl.mu.RLock()
	defer sl.mu.RUnlock()

	current := sl.head
	for i := sl.level - 1; i >= 0; i-- {
		for current.forward[i] != nil && sl.less(current.forward[i].key, key) {
			current = current.forward[i]
		}
	}

	candidate := current.forward[0]
	if candidate != nil && !sl.less(candidate.key, key) && !sl.less(key, candidate.key) {
		return candidate.value, true
	}
	var zero V
	return zero, false
}

func (sl *SkipList[K, V]) Range(from, to K) []V {
	sl.mu.RLock()
	defer sl.mu.RUnlock()

	var results []V
	current := sl.head
	for i := sl.level - 1; i >= 0; i-- {
		for current.forward[i] != nil && sl.less(current.forward[i].key, from) {
			current = current.forward[i]
		}
	}
	current = current.forward[0]
	for current != nil && (sl.less(current.key, to) || (!sl.less(to, current.key) && !sl.less(current.key, to))) {
		results = append(results, current.value)
		current = current.forward[0]
	}
	return results
}
''',
    ),
]

# --- Agent definitions ---

AGENT_NAMES = [
    ("Architect", "bold cyan"),
    ("CodeGen", "bold green"),
    ("Optimizer", "bold yellow"),
    ("Debugger", "bold red"),
    ("Reviewer", "bold magenta"),
    ("Deployer", "bold blue"),
]

AGENT_ACTIONS = [
    "Analyzing dependency graph...",
    "Generating implementation...",
    "Optimizing hot path...",
    "Tracing execution flow...",
    "Refactoring module structure...",
    "Running static analysis...",
    "Vectorizing inner loop...",
    "Inlining critical functions...",
    "Resolving type constraints...",
    "Building AST representation...",
    "Applying transformation pass...",
    "Computing data flow analysis...",
    "Synthesizing test cases...",
    "Profiling memory allocations...",
    "Eliminating dead code paths...",
    "Fusing kernel operations...",
    "Lowering IR to machine code...",
    "Scheduling parallel tasks...",
    "Propagating constants...",
    "Verifying safety invariants...",
]

METRICS_LABELS = [
    "tokens/sec",
    "AST nodes",
    "functions generated",
    "optimizations applied",
    "tests synthesized",
    "type checks passed",
    "lines emitted",
    "modules compiled",
    "cache hit rate %",
    "parallelism factor",
]


class AgentSimulator:
    """Manages the state for one simulated sub-agent."""

    def __init__(self, name: str, color: str):
        self.name = name
        self.color = color
        self.action = random.choice(AGENT_ACTIONS)
        self.snippet_idx = random.randint(0, len(CODE_SNIPPETS) - 1)
        self.char_pos = 0
        self.lines_written = 0
        # Per-agent personality: each agent types/thinks at its own pace
        self.base_speed = random.uniform(4, 14)
        self.chattiness = random.uniform(0.08, 0.25)
        self.token_rate = random.uniform(15, 60)
        self.line_rate = random.uniform(0.3, 2.5)
        self.spinner_offset = random.randint(0, 99)
        # Occasionally pause to "think"
        self._think_cooldown = 0

    def tick(self):
        # Simulate thinking pauses — agent stalls for a few ticks
        if self._think_cooldown > 0:
            self._think_cooldown -= 1
            return
        if random.random() < 0.02:
            self._think_cooldown = random.randint(2, 8)

        _, _, code = CODE_SNIPPETS[self.snippet_idx]

        # Type out characters at this agent's own pace with per-tick jitter
        speed = max(1, int(random.gauss(self.base_speed, self.base_speed * 0.4)))
        self.char_pos = min(self.char_pos + speed, len(code))
        self.lines_written = code[: self.char_pos].count("\n")

        # Switch to new snippet when done
        if self.char_pos >= len(code):
            self.snippet_idx = random.randint(0, len(CODE_SNIPPETS) - 1)
            self.char_pos = 0
            self.action = random.choice(AGENT_ACTIONS)
            # Drift personality slightly over time
            self.base_speed = max(2, self.base_speed + random.uniform(-1.5, 1.5))
            self.token_rate = max(5, self.token_rate + random.uniform(-8, 8))

    def get_visible_code(self) -> tuple[str, str]:
        lang, _, code = CODE_SNIPPETS[self.snippet_idx]
        return lang, code[: self.char_pos]


class Simulation:
    """Main simulation coordinating all agents."""

    def __init__(self):
        self.agents = [AgentSimulator(name, color) for name, color in AGENT_NAMES]
        self.log: deque[tuple[str, str]] = deque(maxlen=18)
        self.tick_count = 0
        self.total_lines = 0
        self.total_tokens = 0
        self.start_time = time.time()
        self.metrics = {label: 0 for label in METRICS_LABELS}

    def update(self):
        self.tick_count += 1
        for agent in self.agents:
            agent.tick()

            # Each agent contributes lines/tokens at its own rate with variance
            self.total_lines += max(0, int(random.gauss(agent.line_rate, agent.line_rate * 0.6)))
            self.total_tokens += max(0, int(random.gauss(agent.token_rate, agent.token_rate * 0.4)))

            # Log events at each agent's own chattiness level
            if random.random() < agent.chattiness:
                _, filename, _ = CODE_SNIPPETS[agent.snippet_idx]
                actions = [
                    f"[{agent.color}]{agent.name}[/] writing [white]{filename}[/]",
                    f"[{agent.color}]{agent.name}[/] {agent.action.lower()}",
                    f"[{agent.color}]{agent.name}[/] completed pass on [white]{filename}[/]",
                    f"[{agent.color}]{agent.name}[/] optimized [white]{random.randint(2,15)}[/] functions",
                    f"[{agent.color}]{agent.name}[/] resolved [white]{random.randint(1,8)}[/] type constraints",
                ]
                ts = datetime.now().strftime("%H:%M:%S.%f")[:-3]
                self.log.append((ts, random.choice(actions)))

        # Metrics: each one grows at its own pace, some bursty, some steady
        for label in self.metrics:
            if random.random() < 0.7:
                self.metrics[label] += random.randint(1, 12)
            elif random.random() < 0.15:
                # Occasional burst
                self.metrics[label] += random.randint(30, 80)

    def build_layout(self) -> Layout:
        layout = Layout()
        layout.split_column(
            Layout(name="header", size=3),
            Layout(name="body"),
            Layout(name="footer", size=3),
        )
        layout["body"].split_row(
            Layout(name="code", ratio=3),
            Layout(name="sidebar", ratio=2),
        )
        layout["sidebar"].split_column(
            Layout(name="agents", ratio=2),
            Layout(name="log", ratio=3),
        )
        return layout

    def render_header(self) -> Panel:
        elapsed = time.time() - self.start_time
        grid = Table.grid(expand=True)
        grid.add_column(justify="left", ratio=1)
        grid.add_column(justify="center", ratio=1)
        grid.add_column(justify="right", ratio=1)
        grid.add_row(
            Text.from_markup("[bold cyan]AUTONOMOUS AI AGENT SYSTEM[/]"),
            Text.from_markup(
                f"[bold white]Lines: {self.total_lines:,}  Tokens: {self.total_tokens:,}[/]"
            ),
            Text.from_markup(
                f"[bold green]ACTIVE[/] [dim]T+{int(elapsed)}s  tick:{self.tick_count}[/]"
            ),
        )
        return Panel(grid, style="bold blue")

    def render_code(self) -> Panel:
        panels = []
        display_agents = self.agents[:3]
        for agent in display_agents:
            lang, visible = agent.get_visible_code()
            _, filename, _ = CODE_SNIPPETS[agent.snippet_idx]
            if visible.strip():
                # Show the most recent lines so the panel follows the typing cursor
                max_visible_lines = 13  # height=16 minus borders/title
                lines = visible.split("\n")
                if len(lines) > max_visible_lines:
                    start_line_num = len(lines) - max_visible_lines + 1
                    visible = "\n".join(lines[-max_visible_lines:])
                else:
                    start_line_num = 1
                syntax = Syntax(
                    visible,
                    lang,
                    theme="monokai",
                    line_numbers=True,
                    word_wrap=False,
                    start_line=start_line_num,
                )
                title = f"[{agent.color}]{agent.name}[/] -> [white]{filename}[/]"
                panels.append(
                    Panel(syntax, title=title, border_style=agent.color, height=16)
                )

        if not panels:
            panels.append(Panel("[dim]Initializing...[/]"))

        return Panel(
            Group(*panels),
            title="[bold white]Code Generation[/]",
            border_style="green",
        )

    def render_agents(self) -> Panel:
        table = Table(expand=True, box=None, show_header=True, header_style="bold")
        table.add_column("Agent", style="bold", width=12)
        table.add_column("Status", width=10)
        table.add_column("Task", ratio=1)

        spinners = ["\u280b", "\u2819", "\u2839", "\u2838", "\u283c", "\u2834", "\u2826", "\u2827", "\u2807", "\u280f"]
        for agent in self.agents:
            spin = spinners[(self.tick_count + agent.spinner_offset) % len(spinners)]
            _, filename, _ = CODE_SNIPPETS[agent.snippet_idx]
            status = Text.from_markup(f"[bold green]{spin} active[/]")
            task_text = Text.from_markup(
                f"[dim]{agent.action}[/]\n[white]{filename}[/] [dim]L{agent.lines_written}[/]"
            )
            table.add_row(
                Text.from_markup(f"[{agent.color}]{agent.name}[/]"),
                status,
                task_text,
            )

        return Panel(table, title="[bold white]Sub-Agents[/]", border_style="cyan")

    def render_log(self) -> Panel:
        log_text = Text()
        for ts, msg in self.log:
            log_text.append(f"[{ts}] ", style="dim")
            log_text.append_text(Text.from_markup(msg))
            log_text.append("\n")

        if not self.log:
            log_text = Text("Waiting for events...", style="dim")

        return Panel(
            log_text,
            title="[bold white]Event Stream[/]",
            border_style="yellow",
        )

    def render_footer(self) -> Panel:
        grid = Table.grid(expand=True)
        cols = 5
        for _ in range(cols):
            grid.add_column(justify="center", ratio=1)

        labels = list(self.metrics.keys())[:cols]
        values = [f"[bold white]{self.metrics[l]:,}[/]" for l in labels]
        dim_labels = [f"[dim]{l}[/]" for l in labels]

        grid.add_row(*[Text.from_markup(v) for v in values])
        grid.add_row(*[Text.from_markup(l) for l in dim_labels])

        return Panel(grid, style="dim blue")

    def render(self) -> Layout:
        layout = self.build_layout()
        layout["header"].update(self.render_header())
        layout["code"].update(self.render_code())
        layout["agents"].update(self.render_agents())
        layout["log"].update(self.render_log())
        layout["footer"].update(self.render_footer())
        return layout


def main():
    console.clear()
    sim = Simulation()

    # Startup splash
    console.print(
        Panel(
            Text.from_markup(
                "[bold cyan]INITIALIZING AUTONOMOUS AI AGENT SYSTEM[/]\n\n"
                "[dim]Loading neural codegen models...[/]\n"
                "[dim]Spawning sub-agent pool...[/]\n"
                "[dim]Connecting to distributed compile cluster...[/]\n"
                "[dim]Calibrating token generation pipeline...[/]"
            ),
            border_style="bold blue",
            title="[bold white]BOOT SEQUENCE[/]",
        )
    )
    for i in range(3, 0, -1):
        console.print(f"  [bold yellow]Starting in {i}...[/]")
        time.sleep(0.6)
    console.clear()

    try:
        with Live(
            sim.render(), console=console, refresh_per_second=8, screen=True
        ) as live:
            while True:
                sim.update()
                live.update(sim.render())
                time.sleep(random.uniform(0.05, 0.12))
    except KeyboardInterrupt:
        console.clear()
        elapsed = time.time() - sim.start_time
        console.print(
            Panel(
                Text.from_markup(
                    f"[bold cyan]SESSION COMPLETE[/]\n\n"
                    f"Duration: [white]{int(elapsed)}s[/]\n"
                    f"Lines generated: [white]{sim.total_lines:,}[/]\n"
                    f"Tokens processed: [white]{sim.total_tokens:,}[/]\n"
                    f"Ticks: [white]{sim.tick_count:,}[/]"
                ),
                border_style="bold green",
                title="[bold white]SHUTDOWN[/]",
            )
        )


if __name__ == "__main__":
    main()
