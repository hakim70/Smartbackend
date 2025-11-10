import React, { useEffect, useState, useRef, useCallback } from 'react';
import './WatchRoom.css';
import Navbar from '../../componants/navbar/Navbar';
import Sidebar from '../../componants/sidebar/Sidebar';

function WatchRoom() {
    const [activeStreams, setActiveStreams] = useState([]);
    const [fullscreenStreamId, setFullscreenStreamId] = useState(null);
    const [pausedStreams, setPausedStreams] = useState(new Set());
    const streamRefs = useRef({});
    const sockets = useRef({});
    const pausedStreamsRef = useRef(pausedStreams); // Ref to track paused streams

    const ws_gateway = import.meta.env.VITE_API_GATEWAY_WS;


    // Update the ref whenever pausedStreams changes
    useEffect(() => {
        pausedStreamsRef.current = pausedStreams;
    }, [pausedStreams]);

    const handlePauseStream = useCallback((id) => {
        setPausedStreams(prev => {
            const newSet = new Set(prev);
            newSet.add(id);
            return newSet;
        });
    }, []);

    const handleResumeStream = useCallback((id) => {
        setPausedStreams(prev => {
            const newSet = new Set(prev);
            newSet.delete(id);
            return newSet;
        });
    }, []);

    useEffect(() => {
        function createStream(streamId) {
            //  const ws = new WebSocket(`ws://127.0.0.1:8003/ws/stream/${streamId}`);
            // const ws = new WebSocket(`${ws_gateway}/streamer/ws/stream/${streamId}`);
            const ws = new WebSocket(`${ws_gateway}/streamer/ws/stream/${streamId}`);


            let hasReceivedData = false;
            ws.onmessage = (event) => {
                if (!hasReceivedData) {
                    hasReceivedData = true;
                    setActiveStreams((prev) => [...prev, { id: streamId, data: event.data }]);
                } else {
                    // Use the ref to get the current paused streams
                    if (!pausedStreamsRef.current.has(streamId)) {
                        setActiveStreams((prev) =>
                            prev.map((s) => (s.id === streamId ? { ...s, data: event.data } : s))
                        );
                    }
                }
            };

            ws.onclose = () => {
                setActiveStreams((prev) => prev.filter((s) => s.id !== streamId));
            };

            ws.onerror = () => {
                ws.close();
            };

            sockets.current[streamId] = ws;
        }

        for (let i = 1; i <= 20; i++) {
            createStream(i);
        }

        return () => {
            Object.values(sockets.current).forEach((ws) => ws.close());
        };
    }, []);

    const handleDoubleClick = (id) => {
        const element = streamRefs.current[id];
        if (!element) return;

        if (document.fullscreenElement) {
            document.exitFullscreen();
            setFullscreenStreamId(null);
        } else {
            if (element.requestFullscreen) {
                element.requestFullscreen();
            } else if (element.webkitRequestFullscreen) {
                element.webkitRequestFullscreen();
            } else if (element.mozRequestFullScreen) {
                element.mozRequestFullScreen();
            } else if (element.msRequestFullscreen) {
                element.msRequestFullscreen();
            }
            setFullscreenStreamId(id);
        }
    };

    // Handle fullscreen change events
    useEffect(() => {
        const handleFullscreenChange = () => {
            if (!document.fullscreenElement) {
                setFullscreenStreamId(null);
            }
        };

        document.addEventListener('fullscreenchange', handleFullscreenChange);
        document.addEventListener('webkitfullscreenchange', handleFullscreenChange);
        document.addEventListener('mozfullscreenchange', handleFullscreenChange);
        document.addEventListener('MSFullscreenChange', handleFullscreenChange);

        return () => {
            document.removeEventListener('fullscreenchange', handleFullscreenChange);
            document.removeEventListener('webkitfullscreenchange', handleFullscreenChange);
            document.removeEventListener('mozfullscreenchange', handleFullscreenChange);
            document.removeEventListener('MSFullscreenChange', handleFullscreenChange);
        };
    }, []);

    return (
        <div className="app-layout">
            <div className="main-content">


                <div className="watch-room">
                    <h1 className="watch-room-title">Live Cameras Supervising</h1>
                    <div className="video-container">
                        {activeStreams.map(({ id, data }) => (
                            <div
                                key={id}
                                className={`camera-card ${fullscreenStreamId === id ? 'fullscreen' : ''}`}
                                ref={(el) => (streamRefs.current[id] = el)}
                                onDoubleClick={() => handleDoubleClick(id)}
                            >
                                <img
                                    src={URL.createObjectURL(new Blob([data], { type: 'image/jpeg' }))}
                                    alt={`Stream ${id}`}
                                    className="camera-image"
                                />
                                <div className="camera-info">
                                    <h3>Stream {id}</h3>
                                    <p>Camera ID: {id}</p>
                                </div>

                                {fullscreenStreamId === id && (
                                    <div className="fullscreen-controls">
                                        {pausedStreams.has(id) ? (
                                            <button onClick={() => handleResumeStream(id)}>Resume Stream</button>
                                        ) : (
                                            <button onClick={() => handlePauseStream(id)}>Pause Stream</button>
                                        )}
                                    </div>
                                )}
                            </div>
                        ))}
                    </div>
                </div>
            </div>
        </div>
    );
}

export default WatchRoom;