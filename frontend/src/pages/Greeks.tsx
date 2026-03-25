import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const Greeks: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>
        Greeks & Sensitivities
      </Typography>
      <Card>
        <CardContent>
          <Typography>PV01, CS01, Vega, Theta analysis</Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Greeks;
