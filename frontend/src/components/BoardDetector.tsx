import { useState } from 'react';

export interface Board {
  port: string;
  name: string;
  fqbn: string;
}

interface BoardsResponse {
  arduino_cli_available: boolean;
  boards: Board[];
  error?: string;
}

interface BoardDetectorProps {
  selectedBoard: Board | null;
  onSelectBoard: (board: Board) => void;
}

export default function BoardDetector({ selectedBoard, onSelectBoard }: BoardDetectorProps) {
  const [boards, setBoards] = useState<Board[]>([]);
  const [status, setStatus] = useState<'idle' | 'loading' | 'done' | 'error'>('idle');
  const [cliMissing, setCliMissing] = useState(false);

  async function detectBoards() {
    setStatus('loading');
    try {
      const res = await fetch('http://localhost:8000/graph/boards');
      const data: BoardsResponse = await res.json();

      if (!data.arduino_cli_available) {
        setCliMissing(true);
        setStatus('error');
        return;
      }

      setCliMissing(false);
      setBoards(data.boards);
      setStatus('done');
    } catch {
      setStatus('error');
    }
  }

  return (
    <div className="board-detector">
      <div className="board-detector__header">
        <span>Teensy</span>
        <button onClick={detectBoards} disabled={status === 'loading'}>
          {status === 'loading' ? '...' : '↻'}
        </button>
      </div>

      {cliMissing && (
        <p className="board-detector__hint">arduino-cli nicht gefunden</p>
      )}

      {status === 'done' && boards.length === 0 && (
        <p className="board-detector__hint">Kein Board erkannt</p>
      )}

      {boards.map((board, i) => (
        <div
          key={i}
          className={`board-detector__board${
            selectedBoard?.port === board.port ? ' board-detector__board--selected' : ''
          }`}
          onClick={() => onSelectBoard(board)}
        >
          <span className="board-detector__name">{board.name}</span>
          <span className="board-detector__port">{board.port}</span>
        </div>
      ))}
    </div>
  );
}
