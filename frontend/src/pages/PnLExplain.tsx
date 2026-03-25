import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const PnLExplain: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>
        PnL Explain
      </Typography>
      <Card>
        <CardContent>
          <Typography>PnL Attribution and trade-level details</Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default PnLExplain;
