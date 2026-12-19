# CS 441 Lecture 11 — Raw Transcript Excerpt & Slide Dump (Consensus & Raft)

## Audio Transcript (auto-captioned, unedited)

[00:00:12] Alright, hey everyone, come on in, grab a seat. Sorry about the five minute delay, the HDMI dongle in this room hates Linux laptops—uh, can folks in the back row see the top line? Cool. Quick logistics before we start: Lab 3 is due Friday at 11:59 PM, no extensions unless you emailed the TAs yesterday, and please stop posting your Go mutex solutions in the public Discord channel, alright?

[00:02:05] Okay, so today we are talking about Raft! Before Raft, there was Paxos. Fun story—back in 1989 Leslie Lamport wrote a paper called "The Part-Time Parliament" about a fictional Greek island where legislators wandered in and out of the chamber. Reviewers thought it was a joke and didn't publish it for like nine years! Lamport used to show up to talks wearing an Indiana Jones hat to pitch it. Anyway, nobody could implement Paxos cleanly in production—actually Google's Chubby paper famously said there are significant gaps between the description of Paxos and a real-world system.

[00:04:40] Wait, someone asked in chat: "What about Byzantine Fault Tolerance like HotStuff or Tendermint?" Great question, totally different threat model—BFT handles malicious nodes lying to you, like blockchains. We are NOT covering BFT today. In Raft we assume crash-stop or crash-recovery faults: servers can crash, restart, drop packets, or get cut off by a network switch, but they do not forge signatures or lie maliciously.

[00:06:15] So imagine you have a 5-node key-value cluster: nodes A, B, C, D, E. Node A is the leader. Clients send writes like `SET balance=500` to A. Now the network router between {A, B} and {C, D, E} dies. Classic network partition! Now {A, B} are on one side, and {C, D, E} are on the other side. Here is the disaster everyone worries about: split-brain. If A keeps accepting writes from clients on its side AND {C, D, E} elect C as a new leader and accept conflicting writes like `SET balance=200`, your database just diverged into two contradictory histories. Once the router comes back, data is corrupted!

[00:09:30] Uh, side note—people always ask whether to deploy etcd, Consul, or ZooKeeper in AWS. Honestly etcd uses Raft, Consul uses Raft, ZooKeeper uses ZAB which is super close, and pricing on managed EKS control planes is a whole different rabbit hole—let's skip cloud pricing and get back to Slide 4.

[00:10:45] How does Raft prevent split-brain? Two interlocking mechanisms. First, **quorums** (majorities). In a 5-node cluster, a majority is floor(5/2) + 1 = 3 nodes. Why majority? Pigeonhole principle! Any two majorities in a 5-node cluster MUST overlap by at least 1 node (3 + 3 = 6 > 5). So you can never have two disjoint groups both form a majority during a partition. Look at our split: {A, B} has only 2 nodes—NOT a majority! {C, D, E} has 3 nodes—YES, a majority.

[00:13:10] Wait—so when A receives `SET balance=500` from a client stuck on the {A, B} side, A appends the entry to its own local log and sends `AppendEntries` to B, C, D, E. B replies yes, so A has 2 copies (A and B). C, D, E are unreachable. Because 2 < 3, A CANNOT commit `SET balance=500`! It never applies it to its state machine and never tells the client "OK, committed". The client times out or retries elsewhere. Meanwhile, on the {C, D, E} side, C's election timeout fires (randomized between 150ms and 300ms so everyone doesn't start an election at the exact same millisecond—that avoids split votes).

[00:16:00] Second mechanism: **Terms**. Time in Raft is sliced into monotonically increasing integers called Terms (Term 1, Term 2, Term 3...). Think of a term like a logical clock or election epoch. At most one leader can be elected in any given term, because every node votes at most once per term and a candidate needs a majority (3 votes) to win. When C times out in Term 1, C increments its `currentTerm` to 2, votes for itself, and sends `RequestVote(term=2)` to D and E. D and E haven't voted in Term 2 yet, and C's log is at least as up-to-date as theirs, so they vote for C. C gets 3 votes -> C becomes Leader for Term 2!

[00:18:45] Oh, I almost forgot a subtle bug people hit in Lab 3! Look at Slide 7. What happens when the network cable gets plugged back in and old Leader A (still stuck in Term 1!) sends an `AppendEntries(term=1)` to C, D, or E? Every RPC in Raft carries the sender's term. When C (in Term 2) sees `term=1 < currentTerm=2`, C immediately rejects the RPC and replies with `term=2`. Even better, when C sends its heartbeat `AppendEntries(term=2)` to A, A sees `term=2 > currentTerm=1`. Rule: ANY server that discovers a higher term MUST immediately update its `currentTerm` to that higher term and convert to Follower! That instantly deposes the stale leader A.

[00:21:20] And what happens to that uncommitted entry `SET balance=500` sitting in A's and B's logs from Term 1? Look at the **Log Matching Property** on Slide 8. Every `AppendEntries` RPC includes `prevLogIndex` and `prevLogTerm`—the index and term of the entry right before the new ones. If a follower's log does not have an entry at `prevLogIndex` with matching `prevLogTerm`, the follower rejects it. The leader decrements `nextIndex` for that follower and retries until it finds the last index where their logs agree. Then the follower deletes all conflicting uncommitted entries from that point onward and overwrites them with the Term 2 leader's entries (`SET balance=200`).

[00:24:10] Oh right—one last thing from the Raft paper Figure 8 (we'll probably put a trick question on the midterm about this, haha): a leader NEVER commits an entry from a *previous* term merely by counting replicas; it only commits entries from its *current* term by counting a majority, and once a current-term entry is committed, all earlier entries are indirectly committed by Log Matching. Wait, check the paper Section 5.4.2 if you want the full proof of Figure 8, we are out of time—don't forget Lab 3 Friday!

---

## Slide Bullets Attached

- **Slide 1:** CS 441 Distributed Systems — Week 6: Raft Consensus (Prof. K. Mehta)
- **Slide 2:** Agenda: Paxos history (skip details), Raft overview, Lab 3 reminders
- **Slide 3:** Failure model: Crash-recovery + asynchronous network partitions (NO Byzantine faults)
- **Slide 4:** Quorum math: Cluster size $N = 2f + 1$. Quorum $Q = \lfloor N/2 \rfloor + 1$. Any two quorums intersect: $Q + Q > N$.
- **Slide 5:** Leader Election: Follower -> Candidate (randomized election timeout 150–300 ms) -> Leader on majority RequestVote. One vote per server per term.
- **Slide 6:** Monotonic Terms: Logical clock. Every RPC carries `term`. Rule: `if rpc.term > currentTerm: currentTerm = rpc.term; state = Follower`.
- **Slide 7:** AppendEntries RPC: `(term, leaderId, prevLogIndex, prevLogTerm, entries[], leaderCommit)`. Reject if `rpc.term < currentTerm` or log mismatch at `prevLogIndex`.
- **Slide 8:** Log Matching & Conflict Truncation: Leader maintains `nextIndex[follower]`. On mismatch, decrement `nextIndex` and retry; follower truncates conflicting uncommitted suffix and appends leader entries.
- **Slide 9:** Recovery Checklist after Network Partition Heals (Operational Runbook for Stale Leader / Diverged Follower):
  - Check term numbers across nodes (`currentTerm`)
  - Verify stale leader stepped down to Follower upon receiving higher term
  - Confirm uncommitted minority entries (`index > commitIndex`) were truncated
  - Confirm follower `matchIndex` catches up to leader `commitIndex`
  - Never force-promote a minority node or manually edit Raft logs without snapshot restore
- **Slide 10:** References: Ongaro & Ousterhout (2014) *In Search of an Understandable Consensus Algorithm* (USENIX ATC). See Textbook Ch. 9.
