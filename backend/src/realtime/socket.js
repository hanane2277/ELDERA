// Socket.IO server (CR-09 chat, CR-11 live notifications).
// The phone connects with its JWT: io(url, { auth: { token } }). Each user joins "user:<id>".
// Events to the phone: "notification", "chat:message", "chat:read", "medications:changed".
// Events from the phone: "chat:send" { to, content } with an acknowledgement { ok, message | error }.
const { Server } = require('socket.io');
const { verifyToken } = require('../utils/jwt');
const userRepository = require('../repositories/userRepository');
const chatService = require('../modules/chat/chat.service');
const hub = require('./hub');

function attachSocketServer(httpServer) {
  const io = new Server(httpServer, { cors: { origin: '*' }, pingInterval: 20000, pingTimeout: 20000 });

  // Same rules as the REST API: valid token, account exists and is active.
  io.use(async (socket, next) => {
    try {
      const payload = verifyToken(socket.handshake.auth?.token || '');
      const user = await userRepository.findById(Number(payload.sub));
      if (!user || !user.is_active) return next(new Error('UNAUTHORIZED'));
      socket.data.userId = user.user_id;
      return next();
    } catch {
      return next(new Error('UNAUTHORIZED'));
    }
  });

  io.on('connection', (socket) => {
    socket.join(`user:${socket.data.userId}`);

    socket.on('chat:send', async (data, ack = () => {}) => {
      try {
        // Re-read the user so a deactivation or approval change takes effect at once.
        const user = await userRepository.findById(socket.data.userId);
        if (!user || !user.is_active) throw new Error('Please log in again');
        if (user.user_type === 'admin' || (user.user_type === 'caregiver' && user.approval_status !== 'approved')) {
          throw new Error('You do not have permission to do this');
        }
        const message = await chatService.send(user, Number(data?.to), data?.content);
        ack({ ok: true, message });
      } catch (e) {
        ack({ ok: false, error: e.message });
      }
    });
  });

  hub.attach(io);
  return io;
}

module.exports = { attachSocketServer };
