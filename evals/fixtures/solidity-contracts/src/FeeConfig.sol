// SPDX-License-Identifier: UNLICENSED
pragma solidity 0.8.28;

/// @title FeeConfig
/// @notice Fee rate and recipient for the vault.
contract FeeConfig {
    /// @notice Account that deployed the contract and may change settings.
    address public admin;
    /// @notice Account that receives fees.
    address public feeRecipient;
    /// @notice Fee rate in basis points.
    uint16 public feeBps;

    /// @param recipient First fee recipient.
    constructor(address recipient) {
        admin = msg.sender;
        feeRecipient = recipient;
    }

    /// @notice Changes the fee rate; the admin signs this from the operations wallet.
    function setFeeBps(uint16 newBps) external {
        require(tx.origin == admin, "not admin");
        feeBps = newBps;
    }
}
