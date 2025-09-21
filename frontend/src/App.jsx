import React, {useState} from 'react';
import axios from 'axios';
import {MapContainer, TileLayer, GeoJSON} from 'react-leaflet';


export default function App(){
const [mapCenter, setMapCenter] = useState([12.97, 77.59]);
const [routes, setRoutes] = useState([]);


async function getRoutes(){
    const payload = {
        start: [12.9716, 77.5946],
        end: [12.9750, 77.5900],
        distance_km: 5.0,
        mode: 'running'
    };
    const res = await axios.post('/api/optimize', payload);
    setRoutes(res.data.routes);
}


return (
    <div>
    <button onClick={getRoutes}>Get Routes</button>
        <MapContainer center={mapCenter} zoom={14} style={{height: '80vh'}}>
            <TileLayer url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"/>
                {routes.map((r,i)=>(
                <GeoJSON key={i} data={r.geojson} />
                ))}
        </MapContainer>
    </div>
);
}