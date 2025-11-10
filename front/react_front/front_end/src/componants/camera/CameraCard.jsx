import React, { useEffect, useRef } from 'react';
import './CameraCard.css';

function CameraCard({ cameraId, socket, isActive }) {
    const imgRef = useRef(null);

    useEffect(() => {
        if (!socket || !isActive) return;

        const handleMessage = (event) => {
            try {
                if (imgRef.current) {
                    const blob = new Blob([event.data], { type: 'image/jpeg' });
                    const url = URL.createObjectURL(blob);
                    imgRef.current.src = url;
                }
            } catch (err) {
                console.error(`Error loading image for camera ${cameraId}:`, err);
            }
        };

        const handleError = (err) => {
            console.error(`WebSocket error for camera ${cameraId}:`, err);
        };

        socket.onmessage = handleMessage;
        socket.onerror = handleError;

        return () => {
            if (socket) {
                socket.onmessage = null;
                socket.onerror = null;
            }
        };
    }, [socket, isActive, cameraId]);

    return (
        <div className="camera-card">
            <div className="camera-header">
                <h3>Camera ID: {cameraId}</h3>
            </div>

            <div className="stream-container">
                {isActive ? (
                    <img
                        ref={imgRef}
                        alt={`Stream for ${cameraId}`}
                        className="camera-stream"
                    />
                ) : (
                    <div className="no-stream">Stream offline</div>
                )}
            </div>

            <div className="camera-footer">
                <span className={`status-indicator ${isActive ? '' : 'offline'}`}>
                    ● {isActive ? 'Live' : 'Offline'}
                </span>
            </div>
        </div>
    );
}

export default CameraCard;
