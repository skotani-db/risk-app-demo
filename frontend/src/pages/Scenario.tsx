import React from 'react';
import { Box, Typography, Card, CardContent } from '@mui/material';

const Scenario: React.FC = () => {
  return (
    <Box>
      <Typography variant="h4" sx={{ mb: 3, fontWeight: 700 }}>
        Scenario Analysis
      </Typography>
      <Card>
        <CardContent>
          <Typography>Market shock scenarios and stress testing</Typography>
        </CardContent>
      </Card>
    </Box>
  );
};

export default Scenario;
