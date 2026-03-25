import React from 'react';
import { Box, Typography, Card, CardContent, Chip } from '@mui/material';

const RiskMonitor: React.FC = () => {
  return (
    <Box>
      <Box sx={{ display: 'flex', alignItems: 'center', gap: 2, mb: 3 }}>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          Real-time Risk Monitor
        </Typography>
        <Chip label="LIVE" color="error" size="small" />
      </Box>
      <Card>
        <CardContent>
          <Typography>Real-time position and risk monitoring</Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default RiskMonitor;
