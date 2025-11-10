import React from 'react';
import logo from '../../assets/logo_ssv.png';

function Logo() {
    return (
        <div
            style={{
                width: '100%',
                height: '100%',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'center',
            }}
        >
            <img
                src={logo}
                alt="Banque de Tunisie Logo"
                style={{
                    maxWidth: '100%',
                    maxHeight: '100%',
                    objectFit: 'contain',
                }}
            />
        </div>
    );
}

export default Logo;
