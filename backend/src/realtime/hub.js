// Real-time hub (CR-09, CR-11): sends events to users who are connected with Socket.IO.
// Every user joins the room "user:<id>", so one user with two phones gets the event on both.
// The Socket.IO server is attached in socket.js; until then (and in the API tests) events are simply dropped.
let io = null;

function attach(server) { io = server; }
function detach() { io = null; }

/** Sends an event to one user (all of their connected devices). */
function emitToUser(userId, event, payload) {
  if (io) io.to(`user:${userId}`).emit(event, payload);
}

/** Is at least one device of this user connected right now? */
function isOnline(userId) {
  return Boolean(io && io.sockets.adapter.rooms.get(`user:${userId}`)?.size);
}

module.exports = { attach, detach, emitToUser, isOnline };
