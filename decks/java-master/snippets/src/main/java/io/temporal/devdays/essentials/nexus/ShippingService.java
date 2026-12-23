package io.temporal.devdays.essentials.nexus;

import io.nexusrpc.Operation;
import io.nexusrpc.Service;

// slide: 24b-nexus.md "The contract: a Nexus Service"
@Service
public interface ShippingService {
  @Operation
  String quote(String orderId);

  @Operation
  String ship(String orderId);
}
// end slide
